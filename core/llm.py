"""
core/llm.py — Gemini free tier client (sirf stdlib: urllib + json).

Design:
  * Koi google-generativeai package nahi — REST endpoint seedha hit karte hain.
    (Hard constraint #2: dependencies minimum)
  * Har call se pehle quota.can_spend("gemini_requests")
  * Fail / no-key / mock_mode -> MockLLM chalu ho jata hai, system crash nahi hota
    (Acceptance test: "Poora system bina kisi API key ke mock mode mein chalta ho")
  * json() helper — LLM se structured JSON nikalta hai aur galat JSON ko repair karta hai
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.error
import urllib.request

from .config import CONFIG
from .logbook import Logbook, retry
from .quota import Quota, QuotaExceeded

log = Logbook("llm")

def _read_env_file():
    """.env file ko manually padho (python-dotenv install karne ki zaroorat nahi)."""
    env_path = os.path.join(CONFIG["_root"], ".env")
    if not os.path.exists(env_path):
        return
    with open(env_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_read_env_file()

API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
MOONSHOT_BASE_URL = os.environ.get("MOONSHOT_BASE_URL", "https://api.moonshot.ai/v1")
MOONSHOT_DEFAULT_MODEL = os.environ.get("MOONSHOT_MODEL", "kimi-k3")


# =====================================================================
# MOCK — bina API key ke poora system chalane ke liye
# =====================================================================
class MockLLM:
    """
    Deterministic fake LLM. Same prompt = same output (hash se seed).
    Isse tests reproducible rehte hain aur pipeline bina internet ke chalti hai.
    """

    name = "mock"

    def generate(self, prompt: str, **_) -> str:
        h = hashlib.sha256(prompt.encode()).hexdigest()[:8]
        if _wants_json(prompt):
            return json.dumps(self._fake_json(prompt, h), ensure_ascii=False)
        return (f"[MOCK-{h}] Ye mock LLM ka jawab hai. Asli output ke liye "
                f".env mein GEMINI_API_KEY daalo aur config.yaml mein mock_mode: false karo.")

    def _fake_json(self, prompt: str, h: str) -> dict:
        p = prompt.lower()
        # ⚠️ Order maayne rakhta hai: sabse SPECIFIC check pehle.
        # (TrendScout ke prompt mein "hook_angle" hota hai, isliye agar
        #  "hook" wala check pehle aa jaye to galat shape return hoti hai.)
        if "content strategist" in p or '"topics"' in p:
            return {"topics": [
                {"topic": f"Wo {n} log jo ek hi raat mein ek gaon se gayab ho gaye",
                 "why": "concrete number + ek raat ka time frame = curiosity gap",
                 "hook_angle": f"{n} log, zero saboot"}
                for n in (14, 7, 23, 5, 31)]}
        # ---- Phase 5: metadata agent ke shapes (specific checks pehle) ----
        if '"titles"' in p:
            return {"titles": [
                f"Wo Raaz Jo 14 Saal Chhupa Raha — Mock Title {h[:4]}",
                "3 Sabooton Ne Poora Case Palat Diya",
                "Ek Raat, 14 Log, Zero Jawab — Asli Kahani",
                "Police File Mein Dabi Wo Kahani Jo Ab Bahar Aayi",
                "Is Gaon Ka Sach Aaj Tak Koi Nahi Jaan Paya"]}
        if '"tags"' in p and "youtube tags" in p:
            return {"tags": [
                "unsolved mystery", "hindi kahani", "suspense story", "true crime hindi",
                "mystery video", "rahasya", "hindi story", "crime story", "dark stories",
                "unsolved case", "mystery hindi", "kahani", "suspense", "thriller story",
                "real story hindi", "shorts story", "viral kahani", "puri kahani"]}
        if '"thumbnail_title"' in p:
            return {"thumbnail_title": "14 LOG GAYAB", "thumbnail_subtitle": "Ek hi raat mein",
                    "colors": ["#0d1117", "#e05d2d", "#2da3a8"],
                    "visual_concept": "flat 2D cartoon — khaali gaon, ek jalti lantern",
                    "emotion": "curiosity", "hook": "number + mystery = click"}
        if '"category"' in p and "options:" in p:
            return {"category": "entertainment"}
        if '"opening"' in p:
            return {"opening": f"Ye kahani {h[:4]} — ek aisi raat ki hai jiska "
                                f"jawab aaj tak nahi mila. Poora sach is video mein."}
        if "longform outline" in p or ("outline" in p and "chapters" in p):
            num_ch = 7
            m = re.search(r"(\d+)\s*chapters", p)
            if m:
                try:
                    num_ch = max(5, int(m.group(1)))
                except Exception:
                    pass
            sec_each = round(600 / num_ch, 1)
            return {
                "title": f"The Dark Mystery of Echo Point #{h}",
                "hook_line": "Do not enter room 404 after midnight.",
                "hook_text_overlay": "ROOM 404: DO NOT ENTER",
                "comment_bait": "Would you stay in this room for $10,000? Comment below!",
                "chapters": [
                    {"n": i + 1, "title": f"Chapter {i+1}: The Discovery Part {i+1}",
                     "beat": f"Key mystery unfold event {i+1}", "target_sec": sec_each}
                    for i in range(num_ch)
                ]
            }
        if "chapter narration" in p or ("chapter" in p and "words" in p and "lines" in p):
            # Calculate target words from prompt or default to ~223
            target_w = 223
            m = re.search(r"(\d+)\s*shabd|(\d+)\s*words", p)
            if m:
                val = m.group(1) or m.group(2)
                try:
                    target_w = max(50, int(val))
                except Exception:
                    pass
            sample_pool = (
                "Yeh ghatna us din shuru hui jab gaon ke sabhi darwaze achanak band ho gaye aur ajeeb awazein aane lagi. "
                "Sabhi log hairan the ki akhir kya hone wala hai aur kisine pucha ki kya kisi ne purani diary check ki hai "
                "jisme is jagah ke baare mein likha tha. Lekin kisi ke paas jawab nahi tha. "
                "Andhera badhta gaya aur ek ek karke roshni bujhne lagi, jaise koi anjaan saya unhe dekh raha ho aur unka peecha "
                "kar raha ho. Us purani haveli se ek aisi thandak nikal rahi thi jo sabhi ke dilon mein khauf bhar rahi thi."
            ).split()
            needed_words = []
            while len(needed_words) < target_w:
                needed_words.extend(sample_pool)
            needed_words = needed_words[:target_w]
            chunk_sz = max(20, len(needed_words) // 4)
            lines = []
            for i in range(0, len(needed_words), chunk_sz):
                sub = " ".join(needed_words[i:i+chunk_sz])
                if sub:
                    lines.append({
                        "speaker": "narrator" if len(lines) % 2 == 0 else "char_a",
                        "text": sub,
                        "emotion": "serious",
                        "role": "body"
                    })
            return {"lines": lines}
        if "scene" in p or "image" in p or "art" in p:
            start_n, end_n = 1, 7
            m_range = re.search(r"scenes?\s*(\d+)\s*to\s*(\d+)", p)
            m_count = re.search(r"(\d+)\s*scenes", p)
            if m_range:
                start_n, end_n = int(m_range.group(1)), int(m_range.group(2))
            elif m_count:
                cnt = min(400, max(1, int(m_count.group(1))))
                start_n, end_n = 1, cnt
            return {
                "character": "a 30-year-old Indian detective in a worn jacket, tired eyes, sharp focus",
                "setting": "an atmospheric mysterious corridor with dramatic shadows",
                "scenes": [
                    {"n": i,
                     "beat": f"Scene {i} unfolding discovery",
                     "prompt": f"flat 2D cartoon, noir shadows, teal-orange, scene {i}",
                     "image_prompt": f"cinematic noir scene {i}, dramatic lighting, character visible, no text",
                     "motion": ["zoom_in", "pan_left", "zoom_out", "pan_right", "punch_in"][i % 5]}
                    for i in range(start_n, end_n + 1)
                ]
            }
        if "hook" in p or "script" in p or "writer" in p:
            return {
                "title": f"Wo raat jab sab kuch badal gaya #{h}",
                "hook_type": "specific_outcome",
                "hook_line": "Is gaon ke 14 log ek hi raat mein gayab ho gaye.",
                "hook_text_overlay": "14 log. Ek raat. Zero saboot.",
                "cast": {
                    "narrator": {"gender": "male", "persona": "gambhir crime-doc narrator, dheemi awaaz"},
                    "char_a": {"name": "Ravi", "gender": "female", "persona": "darawani aawaz, ghabrahat"},
                },
                "lines": [
                    {"speaker": "narrator", "text": "Is gaon ke 14 log ek hi raat mein gayab ho gaye.", "emotion": "curious", "role": "hook"},
                    {"speaker": "char_a", "text": "Police pahunchi to darwaze andar se band the.", "emotion": "nervous", "role": "body"},
                    {"speaker": "narrator", "text": "Chai abhi bhi garam thi, par ghar khaali tha.", "emotion": "serious", "role": "body"},
                    {"speaker": "char_a", "text": "Ek hi cheez mili thi — deewar pe likha ek number.", "emotion": "whispers", "role": "reveal"},
                    {"speaker": "narrator", "text": "Aur wo number aaj bhi kisi ka phone number hai.", "emotion": "serious", "role": "ending"}
                ],
                "body": ["Police pahunchi to darwaze andar se band the.",
                         "Chai abhi bhi garam thi, par ghar khaali tha.",
                         "Ek hi cheez mili thi — deewar pe likha ek number."],
                "ending": "Aur wo number aaj bhi kisi ka phone number hai.",
                "comment_bait": "Tumhe kya lagta hai us number ke peeche asli wajah kya thi?",
                "caption": f"Case #{h} — abhi tak unsolved.",
                "hashtags": ["#unsolvedmystery", "#suspensestory", "#hindistory"],
            }
        return {"mock": True, "hash": h}


def _wants_json(prompt: str) -> bool:
    return "json" in prompt.lower()


# =====================================================================
# GEMINI (real)
# =====================================================================
class GeminiLLM:
    name = "gemini"

    def __init__(self, api_key: str, model: str = DEFAULT_MODEL, quota: Quota | None = None):
        self.api_key = api_key
        self.model = model
        self.quota = quota or Quota()

    def generate(self, prompt: str, *, temperature: float = 0.9, max_tokens: int = 2048,
                 system: str | None = None, history: list[dict] | None = None) -> str:
        # STEP 1: quota check — hard constraint
        try:
            self.quota.check_and_spend("gemini_requests", 1, reason=f"generate:{self.model}")
        except QuotaExceeded:
            raise
        except Exception as q_err:
            log.warn(f"Quota spend check skipped: {q_err}")

        contents = []
        if history:
            for turn in history[-6:]:  # sliding window of last 6 turns
                role = "user" if turn.get("role") in ("user", "human") else "model"
                text = turn.get("content") or turn.get("text") or ""
                if text:
                    contents.append({"role": role, "parts": [{"text": text}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})

        body = {
            "contents": contents,
            "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
        }
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}

        url = f"{API_BASE}/{self.model}:generateContent?key={self.api_key}"

        def _call_model(model_name: str):
            req_url = f"{API_BASE}/{model_name}:generateContent?key={self.api_key}"
            req = urllib.request.Request(
                req_url, data=json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json"}, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=40) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                detail = e.read().decode("utf-8", "replace")[:400]
                if e.code == 429 and ("quota" in detail.lower() or "limit" in detail.lower()):
                    raise QuotaExceeded(f"Gemini API rate/quota limit: {detail}") from e
                raise RuntimeError(f"{e.code} {e.reason} :: {detail}") from e

        try:
            data = _call_model(self.model)
        except (QuotaExceeded, RuntimeError) as e:
            fallback_models = ["gemini-3.5-flash-lite", "gemini-flash-latest", "gemini-3.7-flash"]
            data = None
            for fb in fallback_models:
                if fb == self.model:
                    continue
                try:
                    log.warn(f"Model '{self.model}' unavailable or quota limit — falling back to {fb}",
                             reason=str(e)[:120])
                    data = _call_model(fb)
                    self.model = fb  # Remember working model for subsequent calls
                    break
                except Exception as fb_err:
                    log.warn(f"Fallback {fb} also failed: {fb_err}")
            if data is None:
                raise

        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError):
            reason = data.get("promptFeedback", {}).get("blockReason")
            raise RuntimeError(
                f"Gemini ne text nahi diya. {'Safety block: ' + reason if reason else ''} "
                f"Raw: {json.dumps(data)[:300]}")


# =====================================================================
# MOONSHOT / KIMI K3 (real)
# =====================================================================
class MoonshotLLM:
    """
    Moonshot AI (Kimi K3) client — OpenAI-compatible REST endpoint (stdlib urllib only).
    Har call se pehle quota.check_and_spend("moonshot_requests", 1).
    """

    name = "kimi"

    def __init__(self, api_key: str, model: str | None = None,
                 base_url: str | None = None, quota: Quota | None = None):
        self.api_key = api_key
        self.model = model or os.environ.get("MOONSHOT_MODEL") or MOONSHOT_DEFAULT_MODEL
        raw_url = base_url or os.environ.get("MOONSHOT_BASE_URL") or MOONSHOT_BASE_URL
        self.base_url = raw_url.rstrip("/")
        self.quota = quota or Quota()

    def generate(self, prompt: str, *, temperature: float = 0.9, max_tokens: int = 2048,
                 system: str | None = None, history: list[dict] | None = None, **_kwargs) -> str:
        # STEP 1: quota check — hard constraint (Moonshot is PAID API, daily spend cap)
        self.quota.check_and_spend("moonshot_requests", 1, reason=f"generate:{self.model}")

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        if history:
            for turn in history[-8:]:
                role = "user" if turn.get("role") in ("user", "human") else "assistant"
                text = turn.get("content") or turn.get("text") or ""
                if text:
                    messages.append({"role": role, "content": text})
        messages.append({"role": "user", "content": prompt})

        body = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        endpoint = f"{self.base_url}/chat/completions"
        req = urllib.request.Request(
            endpoint,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        def _call_model():
            try:
                with urllib.request.urlopen(req, timeout=90) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                detail = e.read().decode("utf-8", "replace")[:400]
                if e.code == 401:
                    raise RuntimeError(f"Moonshot API key invalid ya unauthorized (401): {detail}") from e
                if e.code == 429:
                    raise QuotaExceeded(f"Moonshot API rate/quota limit (429): {detail}") from e
                raise RuntimeError(f"Moonshot HTTP error {e.code} {e.reason}: {detail}") from e

        data = retry(_call_model, tries=3, base_delay=1.5, log=log,
                     what=f"Moonshot {self.model} chat/completions")

        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise RuntimeError(f"Moonshot ne content nahi diya. Raw: {json.dumps(data)[:300]}")


# =====================================================================
# OLLAMA CLOUD / HERMES (real)
# =====================================================================
class OllamaCloudLLM:
    """
    Ollama Cloud API client (stdlib urllib only) — OpenAI-compatible REST endpoint.
    Endpoint: https://ollama.com/v1/chat/completions
    Zero external dependencies, supports open-source models (gemma4:31b, gpt-oss:120b, nemotron-3-super).
    """

    name = "ollama"

    def __init__(self, api_key: str, model: str | None = None,
                 base_url: str | None = None, quota: Quota | None = None):
        self.api_key = api_key
        self.model = model or os.environ.get("OLLAMA_MODEL") or "gemma4:31b"
        raw_url = base_url or os.environ.get("OLLAMA_BASE_URL") or "https://ollama.com/v1"
        self.base_url = raw_url.rstrip("/")
        self.quota = quota or Quota()

    def generate(self, prompt: str, *, temperature: float = 0.7, max_tokens: int = 2048,
                 system: str | None = None, history: list[dict] | None = None, **_kwargs) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        if history:
            for turn in history[-8:]:
                role = "user" if turn.get("role") in ("user", "human") else "assistant"
                text = turn.get("content") or turn.get("text") or ""
                if text:
                    messages.append({"role": role, "content": text})
        messages.append({"role": "user", "content": prompt})

        endpoint = f"{self.base_url}/chat/completions"

        def _call_model(target_model: str):
            body = {
                "model": target_model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            req = urllib.request.Request(
                endpoint,
                data=json.dumps(body).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                detail = e.read().decode("utf-8", "replace")[:400]
                if e.code == 401:
                    raise RuntimeError(f"Ollama Cloud API key invalid/unauthorized (401): {detail}") from e
                if e.code == 429:
                    raise QuotaExceeded(f"Ollama Cloud API rate limit (429): {detail}") from e
                raise RuntimeError(f"Ollama Cloud HTTP error {e.code} {e.reason}: {detail}") from e

        fallback_models = [self.model, "gemma4:31b", "gpt-oss:120b", "nemotron-3-super"]
        seen = set()
        models_to_try = [m for m in fallback_models if not (m in seen or seen.add(m))]

        data = None
        last_err = None
        for m in models_to_try:
            try:
                data = retry(lambda: _call_model(m), tries=2, base_delay=1.0, log=log,
                             what=f"Ollama Cloud {m} chat/completions")
                self.model = m
                break
            except Exception as err:
                last_err = err
                log.warn(f"Ollama Cloud model {m} failed, trying next: {err}")

        if data is None:
            raise RuntimeError(f"Ollama Cloud request failed: {last_err}")

        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise RuntimeError(f"Ollama Cloud ne content nahi diya. Raw: {json.dumps(data)[:300]}")


# =====================================================================
# ARENA / OPENCODE ARENA (OpenCode server or api.arena.ai)
# =====================================================================
def _resolve_arena_credentials() -> tuple[str | None, str | None, str]:
    """
    Resolve OpenCode base URL, Arena API key, and default model from environment
    or local OpenCode auth state without logging or exposing secrets.
    """
    opencode_url = (os.environ.get("OPENCODE_BASE_URL") or "").strip().rstrip("/")
    arena_key = (os.environ.get("ARENA_API_KEY") or "").strip()
    model = (os.environ.get("ARENA_MODEL") or os.environ.get("OPENCODE_MODEL") or "coding-router-preview").strip()

    is_prod = (
        os.environ.get("RENDER") == "true"
        or os.environ.get("APP_ENV", "").lower() in ("production", "prod")
        or os.environ.get("ENV", "").lower() in ("production", "prod")
    )
    if not is_prod and not opencode_url:
        # Local OpenCode server fallback when running on developer workstation
        opencode_url = "http://127.0.0.1:4096"

    if not is_prod and not arena_key:
        try:
            auth_path = os.path.join(os.path.expanduser("~"), ".local", "share", "opencode", "auth.json")
            if os.path.exists(auth_path):
                with open(auth_path, encoding="utf-8") as f:
                    auth_data = json.load(f)
                node = auth_data.get("arena") or {}
                arena_key = (node.get("key") or node.get("access") or "").strip()
        except Exception:
            pass

    return opencode_url or None, arena_key or None, model


def _urlopen_respecting_loopback(req: urllib.request.Request, url: str, timeout: int):
    """Bypass HTTP/HTTPS proxy env vars for loopback URLs so local OpenCode stays reachable."""
    from urllib.parse import urlparse
    host = (urlparse(url).hostname or "").lower()
    if host in ("127.0.0.1", "localhost", "::1"):
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        return opener.open(req, timeout=timeout)
    return urllib.request.urlopen(req, timeout=timeout)


class ArenaLLM:
    """
    OpenCode Arena + Arena API client (stdlib urllib only).
    Prefers direct Arena OpenAI-compatible endpoint when ARENA_API_KEY is available
    for low latency, or delegates through an active OpenCode Server (/session -> /message).
    """

    name = "arena"

    def __init__(self, api_key: str | None = None, model: str | None = None,
                 opencode_url: str | None = None, base_url: str | None = None,
                 quota: Quota | None = None):
        resolved_oc_url, resolved_key, default_model = _resolve_arena_credentials()
        self.api_key = (api_key if api_key is not None else resolved_key) or ""
        self.opencode_url = (opencode_url if opencode_url is not None else resolved_oc_url)
        self.base_url = (base_url or os.environ.get("ARENA_BASE_URL") or "https://api.arena.ai/v1").rstrip("/")
        self.model = model or default_model
        self.quota = quota

    def _call_opencode_session(self, prompt: str, system: str | None = None,
                               history: list[dict] | None = None,
                               timeout: int = 90) -> str:
        """Create/run an OpenCode session message via local or remote OpenCode server."""
        if not self.opencode_url:
            raise RuntimeError("OPENCODE_BASE_URL configured nahi hai")
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        password = (os.environ.get("OPENCODE_SERVER_PASSWORD") or "").strip()
        bearer = (os.environ.get("OPENCODE_BEARER_TOKEN") or "").strip()
        if bearer:
            headers["Authorization"] = f"Bearer {bearer}"
        elif password:
            import base64
            user = (os.environ.get("OPENCODE_SERVER_USERNAME") or "opencode").strip()
            tok = base64.b64encode(f"{user}:{password}".encode("utf-8")).decode("ascii")
            headers["Authorization"] = f"Basic {tok}"

        sess_url = f"{self.opencode_url}/session"
        sess_req = urllib.request.Request(
            sess_url,
            data=json.dumps({"title": "AUTOPILOT LLM Prompt"}).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with _urlopen_respecting_loopback(sess_req, sess_url, timeout=15) as r:
            sess_data = json.loads(r.read().decode("utf-8"))
        sid = sess_data.get("id")
        if not sid:
            raise RuntimeError("OpenCode ne session id nahi di")

        assembled = []
        if system:
            assembled.append(f"[SYSTEM]\n{system}")
        if history:
            for turn in history[-6:]:
                role = "User" if turn.get("role") in ("user", "human") else "Assistant"
                text = turn.get("content") or turn.get("text") or ""
                if text:
                    assembled.append(f"[{role}] {text}")
        assembled.append(prompt)
        full_prompt = "\n\n".join(assembled)

        model_id = self.model.split("/", 1)[1] if self.model.startswith("arena/") else self.model
        msg_url = f"{self.opencode_url}/session/{sid}/message"
        msg_req = urllib.request.Request(
            msg_url,
            data=json.dumps({
                "model": {"providerID": "arena", "modelID": model_id},
                "parts": [{"type": "text", "text": full_prompt}],
            }).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with _urlopen_respecting_loopback(msg_req, msg_url, timeout=timeout) as r:
            payload = json.loads(r.read().decode("utf-8"))

        err = ((payload.get("info") or {}).get("error"))
        if err:
            raise RuntimeError(f"OpenCode Arena error: {err}")
        texts = [p.get("text", "") for p in (payload.get("parts") or []) if p.get("type") == "text"]
        out = "\n".join(t for t in texts if t).strip()
        if not out:
            raise RuntimeError(f"OpenCode Arena ne empty response diya: {json.dumps(payload)[:240]}")
        return out

    def _call_direct_arena(self, prompt: str, *, temperature: float = 0.8,
                           max_tokens: int = 16384, system: str | None = None,
                           history: list[dict] | None = None) -> str:
        """Direct OpenAI-compatible call to Arena API."""
        if not self.api_key:
            raise RuntimeError("ARENA_API_KEY configured nahi hai")
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        if history:
            for turn in history[-8:]:
                role = "user" if turn.get("role") in ("user", "human") else "assistant"
                text = turn.get("content") or turn.get("text") or ""
                if text:
                    messages.append({"role": role, "content": text})
        messages.append({"role": "user", "content": prompt})

        model_id = self.model.split("/", 1)[1] if self.model.startswith("arena/") else self.model
        effective_max_tokens = max(int(max_tokens or 0), 16384)
        endpoint = f"{self.base_url}/chat/completions"
        req = urllib.request.Request(
            endpoint,
            data=json.dumps({
                "model": model_id,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": effective_max_tokens,
            }).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
                "User-Agent": "Autopilot/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:400]
            if e.code == 429:
                raise QuotaExceeded(f"Arena rate limit (429): {detail}") from e
            raise RuntimeError(f"Arena HTTP error {e.code}: {detail}") from e
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise RuntimeError(f"Arena ne content nahi diya: {json.dumps(data)[:240]}")

    def generate(self, prompt: str, *, temperature: float = 0.8, max_tokens: int = 2048,
                 system: str | None = None, history: list[dict] | None = None,
                 use_opencode_session: bool | None = None, **_kwargs) -> str:
        prefer_session = (
            use_opencode_session
            if use_opencode_session is not None
            else os.environ.get("OPENCODE_USE_SESSION", "").lower() == "true"
        )
        errors = []
        if prefer_session and self.opencode_url:
            try:
                return self._call_opencode_session(prompt, system=system, history=history)
            except Exception as e:
                errors.append(f"opencode_session: {e}")
        if self.api_key:
            try:
                return self._call_direct_arena(
                    prompt, temperature=temperature, max_tokens=max_tokens,
                    system=system, history=history,
                )
            except Exception as e:
                errors.append(f"arena_api: {e}")
        if not prefer_session and self.opencode_url:
            try:
                return self._call_opencode_session(prompt, system=system, history=history)
            except Exception as e:
                errors.append(f"opencode_session: {e}")
        raise RuntimeError("Arena backend fail: " + " | ".join(errors))


def _normalize_provider(p: str) -> str:
    p = (p or "").strip().lower()
    if p in ("moonshot", "kimi", "kimi-k3"):
        return "kimi"
    if p in ("gemini", "google"):
        return "gemini"
    if p in ("ollama", "ollama-cloud", "ollamacloud", "hermes"):
        return "ollama"
    if p in ("arena", "opencode", "opencode-arena", "opencode_arena"):
        return "arena"
    if p == "mock":
        return "mock"
    return p


# =====================================================================
# LLM — wrapper jo fallback chain sambhalta hai
# =====================================================================
class LLM:
    """
    Yahi class agents use karte hain.
        llm = LLM()
        text = llm.ask("...")
        data = llm.json("... JSON mein jawab do ...")
    """

    def __init__(self, quota: Quota | None = None, force_mock: bool | None = None,
                 agent_name: str | None = None):
        self.quota = quota
        self.force_mock = force_mock
        self.agent_name = agent_name
        self.backends = []

        mock = (CONFIG.get("mock_mode", False) if force_mock is None else force_mock)
        if self.agent_name == "copilot" and force_mock is None:
            mock = False

        if mock:
            self.backends = [MockLLM()]
            self.backend = self.backends[0]
            log.info(f"LLM [{self.agent_name or 'global'}] MOCK mode mein hai (config.yaml -> mock_mode: false karke real karo)")
            return

        try:
            from core.provider_registry import AIModelConfigManager
            AIModelConfigManager._ensure_loaded()
        except Exception:
            pass

        gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
        moonshot_key = os.environ.get("MOONSHOT_API_KEY", "").strip()
        ollama_key = os.environ.get("OLLAMA_API_KEY", "").strip()
        opencode_url, arena_key, _ = _resolve_arena_credentials()

        order = self._resolve_order(agent_name)

        for name in order:
            if name == "arena":
                if arena_key or opencode_url:
                    self.backends.append(ArenaLLM(api_key=arena_key or "", opencode_url=opencode_url, quota=quota))
                else:
                    log.warn("ARENA_API_KEY / OPENCODE_BASE_URL nahi mili — arena backend skip ho raha hai")
            elif name == "ollama":
                if ollama_key:
                    self.backends.append(OllamaCloudLLM(ollama_key, quota=quota))
                else:
                    log.warn("OLLAMA_API_KEY nahi mili — ollama backend skip ho raha hai")
            elif name == "kimi":
                if moonshot_key:
                    self.backends.append(MoonshotLLM(moonshot_key, quota=quota))
                else:
                    log.warn(f"MOONSHOT_API_KEY nahi mili — kimi backend skip ho raha hai")
            elif name == "gemini":
                if gemini_key:
                    self.backends.append(GeminiLLM(gemini_key, quota=quota))
                else:
                    log.warn(f"GEMINI_API_KEY nahi mili — gemini backend skip ho raha hai")
            elif name == "mock":
                self.backends.append(MockLLM())

        if not any(not isinstance(b, MockLLM) for b in self.backends):
            if not self.backends:
                self.backends = [MockLLM()]
            log.warn("Koi valid LLM API key nahi mili — mock pe gir gaye. "
                     ".env mein ARENA_API_KEY, OLLAMA_API_KEY, GEMINI_API_KEY ya MOONSHOT_API_KEY daalo")
        elif not any(isinstance(b, MockLLM) for b in self.backends):
            # Mock hamesha aakhri resort hona chahiye
            self.backends.append(MockLLM())

        self.backend = self.backends[0]
        chain_str = " -> ".join(b.name for b in self.backends)
        log.info(f"LLM [{self.agent_name or 'global'}] routing chain: {chain_str}")
        if isinstance(self.backend, ArenaLLM):
            log.ok(f"OpenCode Arena connected: {self.backend.model}")
        elif isinstance(self.backend, OllamaCloudLLM):
            log.ok(f"Ollama Cloud connected: {self.backend.model} ({self.backend.base_url})")
        elif isinstance(self.backend, GeminiLLM):
            log.ok(f"Gemini connected: {self.backend.model}")
        elif isinstance(self.backend, MoonshotLLM):
            log.ok(f"Moonshot connected: {self.backend.model} ({self.backend.base_url})")

    def _resolve_order(self, agent_name: str | None) -> list[str]:
        """Env vars aur config.yaml ke mutabiq providers ka order return karo."""
        # 1. LLM_FALLBACK_ORDER agar diya hai to sabse pehle usse maano
        fallback_order = os.environ.get("LLM_FALLBACK_ORDER", "").strip()
        if fallback_order:
            chain = [_normalize_provider(p) for p in fallback_order.split(",") if p.strip()]
            if "mock" not in chain:
                chain.append("mock")
            return chain

        # 2. Per-agent override in config.yaml (llm_routing)
        routing_cfg = CONFIG.get("llm_routing") or {}
        agent_pref = None
        if agent_name and isinstance(routing_cfg, dict):
            raw_pref = routing_cfg.get(agent_name)
            if raw_pref:
                agent_pref = _normalize_provider(str(raw_pref))

        # 3. Global LLM_PROVIDER
        global_provider = _normalize_provider(os.environ.get("LLM_PROVIDER", "auto"))

        # 4. Global LLM_PRIMARY
        global_primary = _normalize_provider(os.environ.get("LLM_PRIMARY", "auto"))

        target_pref = agent_pref or (global_provider if global_provider != "auto" else None)

        ollama_key = os.environ.get("OLLAMA_API_KEY", "").strip()
        gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
        moonshot_key = os.environ.get("MOONSHOT_API_KEY", "").strip()
        explicit_arena = bool(
            os.environ.get("ARENA_API_KEY", "").strip()
            or os.environ.get("OPENCODE_BASE_URL", "").strip()
        )

        if target_pref == "arena":
            return ["arena", "gemini", "ollama", "kimi", "mock"]
        if target_pref == "ollama":
            return ["ollama", "gemini", "kimi", "mock"]
        if target_pref == "kimi":
            return ["kimi", "gemini", "ollama", "mock"]
        if target_pref == "gemini":
            return ["gemini", "ollama", "kimi", "mock"]
        if target_pref == "mock":
            return ["mock"]

        # Copilot agent defaults to Ollama Cloud / Hermes if key available
        if agent_name == "copilot" and ollama_key:
            return ["ollama", "gemini", "kimi", "mock"]

        # auto mode order based on available keys:
        chain = []
        if global_primary == "arena":
            chain.append("arena")
        elif global_primary == "ollama" and ollama_key:
            chain.append("ollama")
        elif global_primary == "kimi" and moonshot_key:
            chain.append("kimi")
        elif gemini_key:
            chain.append("gemini")

        if explicit_arena and "arena" not in chain:
            chain.append("arena")
        for prov, key in [("ollama", ollama_key), ("gemini", gemini_key), ("kimi", moonshot_key)]:
            if key and prov not in chain:
                chain.append(prov)

        chain.append("mock")
        return chain

    def for_agent(self, agent_name: str) -> "LLM":
        """Naya LLM instance banao is agent ke specific routing ke saath."""
        if self.agent_name == agent_name:
            return self
        return LLM(quota=self.quota, force_mock=self.force_mock, agent_name=agent_name)

    @property
    def is_mock(self) -> bool:
        return isinstance(self.backend, MockLLM)

    def ask(self, prompt: str, **kw) -> str:
        """Plain text jawab. Har provider koshish karega, fail ho to agla provider."""
        had_real_backend = any(not isinstance(b, MockLLM) for b in self.backends)
        last_error = None
        for backend in self.backends:
            if isinstance(backend, MockLLM):
                if had_real_backend:
                    log.warn("⚠️  Saare real LLM fail ho gaye — ye output MOCK hai, asli LLM ka nahi. Quality kam hogi.")
                if self.agent_name == "copilot" and had_real_backend:
                    raise RuntimeError(f"All active AI providers failed to generate answer: {last_error}")
                return backend.generate(prompt, **kw)
            try:
                ans = backend.generate(prompt, **kw)
                log.ok(f"LLM [{self.agent_name or 'global'}] served by {backend.name} ({getattr(backend, 'model', '')})")
                return ans
            except QuotaExceeded as e:
                log.warn(f"[{backend.name}] quota khatam, agla backend try karte hain: {e}")
                last_error = e
            except Exception as e:  # noqa: BLE001
                log.error(f"[{backend.name}] call fail — agla backend try karte hain", e)
                last_error = e

        if self.agent_name == "copilot" and had_real_backend:
            raise RuntimeError(f"All real AI backends failed: {last_error}")
        fallback = MockLLM().generate(prompt)
        if had_real_backend:
            log.warn("⚠️  Ye output MOCK hai, asli LLM ka nahi. Quality kam hogi.")
        return fallback

    def json(self, prompt: str, *, schema_hint: str = "", tries: int = 2, **kw) -> dict:
        """
        Structured output. LLM aksar ```json fences ya extra text daal deta hai —
        _extract_json usse saaf karta hai. Phir bhi fail ho to mock JSON.
        """
        full = prompt
        if schema_hint:
            full += f"\n\nSirf valid JSON return karo, ye shape:\n{schema_hint}\nKoi extra text nahi."
        elif "json" not in prompt.lower():
            full += "\n\nSirf valid JSON return karo. Koi markdown fence nahi, koi extra text nahi."

        for attempt in range(tries):
            raw = self.ask(full, **kw)
            parsed = _extract_json(raw)
            if parsed is not None:
                return parsed
            log.warn(f"LLM ne galat JSON diya (koshish {attempt+1}/{tries}), dobara poochhte hain",
                     sample=raw[:160])
            full = prompt + "\n\nPICHHLI BAAR JSON INVALID THA. Sirf raw JSON object bhejo."
        log.error("JSON parse har baar fail — mock JSON use kar rahe hain")
        return json.loads(MockLLM().generate(prompt + " json"))


def _extract_json(text: str) -> dict | None:
    """```json fence hatao, phir pehla balanced {...} block nikalo."""
    if not text:
        return None
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t, flags=re.MULTILINE).strip()
    try:
        v = json.loads(t, strict=False)
        return v if isinstance(v, dict) else {"data": v}
    except Exception:
        pass
    try:
        clean = re.sub(r",\s*([\]}])", r"\1", t)
        v = json.loads(clean, strict=False)
        return v if isinstance(v, dict) else {"data": v}
    except Exception:
        pass
    start = t.find("{")
    if start == -1:
        return None
    depth, in_str, esc = 0, False, False
    for i, ch in enumerate(t[start:], start):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                sub = t[start:i + 1]
                try:
                    return json.loads(sub, strict=False)
                except Exception:
                    try:
                        clean_sub = re.sub(r",\s*([\]}])", r"\1", sub)
                        return json.loads(clean_sub, strict=False)
                    except Exception:
                        return None
    return None


if __name__ == "__main__":
    llm = LLM()
    print("mock?", llm.is_mock)
    print(json.dumps(llm.json("Ek suspense script JSON mein do"), indent=2, ensure_ascii=False))
