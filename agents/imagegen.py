"""
agents/imagegen.py — Image prompts -> asli JPG files. Fallback chain ke saath.

Chain (pehla fail ho to agla, kabhi crash nahi):
  1. pollinations       — https://image.pollinations.ai — koi API key nahi, free
  2. gemini_image       — Gemini free tier (agar key hai)
  3. local_placeholder  — gradient + text card (Pillow se, ya Pillow na ho to raw PPM->JPG nahi;
                          hum minimal BMP/PPM ki jagah Pillow use karte hain)

Hard constraint #3: silently fail mat karna. Har provider ka result log hota hai,
aur agar teeno fail ho jaayein to exception raise hoti hai (chupke se aage nahi badhte).
"""

from __future__ import annotations

import hashlib
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from core.config import CONFIG
from core.logbook import Logbook, retry

log = Logbook("imagegen")

# Pollinations ko browser jaisa UA + Referer chahiye
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
    "Referer": "https://pollinations.ai/",
}
UA = HEADERS["User-Agent"]

# 9:16 HD render — crisp, sharp 720x1280 base for 1080x1920 YouTube Shorts.
GEN_W, GEN_H = 720, 1280


class ImageGen:
    def __init__(self, providers: list[str] | None = None):
        self.providers = providers or ["pollinations", "gemini_image", "local_placeholder"]
        self.stats = {p: {"ok": 0, "fail": 0} for p in self.providers}

    # ------------------------------------------------------------------
    def generate_all(self, scenes: list[dict], out_dir: str | Path,
                     seed_base: int | None = None) -> list[dict]:
        """
        Saare scenes ki images banao.
        Return: har scene mein 'path' aur 'provider' keys add karke wapas.
        """
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        results = []
        for sc in scenes:
            path = out_dir / sc["file"]
            # Visual reuse check (>0.9 similarity from earlier scene)
            if sc.get("reuse_from") and sc.get("reuse_file"):
                src_path = out_dir / sc["reuse_file"]
                if src_path.exists() and src_path.stat().st_size > 5000:
                    import shutil
                    shutil.copy(src_path, path)
                    log.info(f"Visual reuse: {sc['reuse_file']} -> {sc['file']}")
                    self.stats.setdefault("pollinations", {"ok": 0, "fail": 0})
                    self.stats["pollinations"]["ok"] += 1
                    results.append({**sc, "path": str(path), "provider": "reused", "seed": sc.get("seed", 42)})
                    continue

            # Cache check: agar valid REAL image maujood hai to reuse karo (ignore tiny placeholder cards)
            if path.exists() and path.stat().st_size > 42000:
                log.info(f"Image {sc['file']} already exists ({path.stat().st_size // 1024} KB), reusing.")
                self.stats["pollinations"]["ok"] += 1
                results.append({**sc, "path": str(path), "provider": "cached", "seed": sc.get("seed", 42)})
                continue
            # seed fix rakhna: same story = same style feel (consistency)
            seed = sc.get("seed") or ((seed_base or 42) + sc["n"])
            provider = self.generate_one(sc["image_prompt"], path, seed=seed)
            results.append({**sc, "path": str(path), "provider": provider, "seed": seed})
            # Polite delay between consecutive generations (shorter on cloud to avoid timeout)
            time.sleep(1 if os.environ.get("PORT") else 3)
        summary = {p: f"{s['ok']}✅/{s['fail']}❌" for p, s in self.stats.items() if s["ok"] or s["fail"]}
        log.ok(f"{len(results)} images ready", providers=summary, folder=str(out_dir))
        return results

    # ------------------------------------------------------------------
    def generate_one(self, prompt: str, path: Path, seed: int = 42) -> str:
        """Ek image banao. Har provider try karo. Sab fail = exception."""
        errors = []
        for prov in self.providers:
            try:
                fn = getattr(self, f"_p_{prov}")
                fn(prompt, path, seed)
                if not path.exists() or path.stat().st_size < 1000:
                    raise RuntimeError("file bani par khaali/too small hai")
                self.stats[prov]["ok"] += 1
                log.debug(f"image OK via {prov}", file=path.name, kb=path.stat().st_size // 1024)
                return prov
            except Exception as e:  # noqa: BLE001
                self.stats[prov]["fail"] += 1
                log.warn(f"provider {prov} fail: {e}", prompt_preview=prompt[:60])
                errors.append(f"{prov}: {e}")
        raise RuntimeError(f"Saare image providers fail ho gaye for {path.name}:\n  " +
                           "\n  ".join(errors))

    # ---------------- provider 1: pollinations ----------------
    def _p_pollinations(self, prompt: str, path: Path, seed: int):
        import ssl
        enc = urllib.parse.quote(prompt[:650], safe="")
        url = (f"https://image.pollinations.ai/prompt/{enc}"
               f"?width={GEN_W}&height={GEN_H}&seed={seed}&nologo=true")

        def _fetch():
            req = urllib.request.Request(url, headers=HEADERS)
            try:
                with urllib.request.urlopen(req, timeout=50) as r:
                    data = r.read()
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    time.sleep(5)
                    raise RuntimeError("Pollinations rate-limited (429)") from e
                raise
            except (ssl.SSLError, urllib.error.URLError) as e:
                unverified_ctx = ssl._create_unverified_context()
                with urllib.request.urlopen(req, timeout=50, context=unverified_ctx) as r:
                    data = r.read()
            except Exception:
                raise
            if len(data) < 1000:
                raise RuntimeError(f"response bahut chhota ({len(data)} bytes)")
            if not (data[:2] == b"\xff\xd8" or data[:8].startswith(b"\x89PNG")):
                raise RuntimeError(f"JPEG/PNG nahi mila, mila: {data[:40]!r}")
            path.write_bytes(data)
            try:
                from PIL import Image
                with Image.open(path) as img:
                    img.load()
                    rgb = img.convert("RGB")
                    rgb.save(path, "JPEG", quality=95)
            except Exception as pe:
                log.debug(f"Pillow image sanitize info: {pe}")

        # Robust retries for diffusion generation (15-40s per image)
        last_err = None
        for attempt, wait in enumerate([0, 4, 6, 8]):
            if wait:
                log.debug(f"Pollinations retry {attempt} — {wait}s wait")
                time.sleep(wait)
            try:
                _fetch()
                return
            except Exception as e:
                last_err = e
        try:
            self._p_pollinations_v2(prompt, path, seed)
            return
        except Exception:
            pass
        raise RuntimeError(f"Pollinations retries ke baad bhi fail: {last_err}")

    # ---------------- provider 2: gemini image ----------------
    def _p_gemini_image(self, prompt: str, path: Path, seed: int):
        import base64
        import json
        import os
        key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not key:
            raise RuntimeError("GEMINI_API_KEY nahi hai")
        preferred = os.environ.get("GEMINI_IMAGE_MODEL", "").strip()
        models = [m for m in [preferred, "gemini-2.5-flash-image", "gemini-3.1-flash-image-preview"] if m]
        body = {"contents": [{"parts": [{"text": prompt[:1800]}]}],
                "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}}

        last_err: Exception | None = None
        for model in models:
            url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
                   f"{model}:generateContent?key={key}")

            def _fetch():
                req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                             headers={"Content-Type": "application/json"})
                try:
                    with urllib.request.urlopen(req, timeout=90) as r:
                        data = json.loads(r.read())
                except urllib.error.HTTPError as e:
                    if e.code == 429:
                        time.sleep(10)
                        raise RuntimeError("Gemini rate limited (429)") from e
                    raise
                for cand in data.get("candidates", []):
                    for part in cand.get("content", {}).get("parts", []):
                        if "inlineData" in part:
                            path.write_bytes(base64.b64decode(part["inlineData"]["data"]))
                            return
                raise RuntimeError("response mein koi image nahi mili")

            try:
                retry(_fetch, tries=2, base_delay=6.0, log=log, what=f"gemini image {model} {path.name}")
                return
            except Exception as err:
                last_err = err
        raise RuntimeError(f"Gemini image generation fail: {last_err}")

    # ---------------- provider 3: pollinations v2 (backup URL) ----------------
    def _p_pollinations_v2(self, prompt: str, path: Path, seed: int):
        """Alternate pollinations endpoint as backup."""
        import json as _json
        import ssl
        enc = urllib.parse.quote(prompt[:300], safe="")
        # Try pollinations with turbo model
        url = f"https://image.pollinations.ai/prompt/{enc}?width={GEN_W}&height={GEN_H}&seed={seed}&nologo=true&model=turbo"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=50) as r:
                data = r.read()
        except (ssl.SSLError, urllib.error.URLError):
            unverified_ctx = ssl._create_unverified_context()
            with urllib.request.urlopen(req, timeout=50, context=unverified_ctx) as r:
                data = r.read()
        if len(data) < 1000:
            raise RuntimeError(f"v2 response too small ({len(data)} bytes)")
        if not (data[:2] == b"\xff\xd8" or data[:8].startswith(b"\x89PNG")):
            raise RuntimeError("Not a valid image")
        path.write_bytes(data)

    # ---------------- provider 3: local placeholder ----------------
    def _p_local_placeholder(self, prompt: str, path: Path, seed: int):
        """
        Aakhri sahara. Gradient + prompt ka chhota text card.
        Ye publish karne layak NAHI hai — validate.py isse pakdega (Phase 4).
        Iska maqsad sirf ye hai ki pipeline ruke nahi.
        """
        try:
            from PIL import Image, ImageDraw
        except ImportError as e:
            raise RuntimeError("Pillow nahi hai — `pip install Pillow` karo") from e

        h = int(hashlib.sha256(prompt.encode()).hexdigest()[:6], 16)
        c1 = ((h >> 16) % 60 + 10, (h >> 8) % 60 + 20, (h % 60) + 40)
        c2 = (c1[0] + 40, c1[1] + 30, c1[2] + 60)

        img = Image.new("RGB", (GEN_W, GEN_H), c1)
        d = ImageDraw.Draw(img)
        for y in range(GEN_H):   # vertical gradient
            t = y / GEN_H
            d.line([(0, y), (GEN_W, y)],
                   fill=tuple(int(a + (b - a) * t) for a, b in zip(c1, c2)))
        # simple vignette-ish frame
        d.rectangle([20, 20, GEN_W - 20, GEN_H - 20], outline=(230, 230, 230), width=3)

        words = prompt.replace("SCENE:", "\nSCENE:").split()
        lines, cur = [], ""
        for w in words[:40]:
            if len(cur) + len(w) > 26:
                lines.append(cur); cur = w
            else:
                cur = f"{cur} {w}".strip()
        lines.append(cur)
        y = GEN_H // 2 - len(lines) * 12
        for ln in lines[:14]:
            d.text((40, y), ln, fill=(240, 240, 240))
            y += 24
        d.text((40, 60), "PLACEHOLDER — publish mat karna", fill=(255, 120, 120))
        img.save(path, "JPEG", quality=88)
        log.warn(f"PLACEHOLDER image bani: {path.name} — "
                 f"iska matlab pollinations aur gemini dono fail hue")


if __name__ == "__main__":
    ig = ImageGen()
    p = Path("output/_test_img.jpg")
    p.parent.mkdir(exist_ok=True)
    print("provider used:", ig.generate_one(
        "flat 2D cartoon, noir shadows, teal orange, a locked wooden door at night, "
        "vertical 9:16, no text", p))
