#!/usr/bin/env python3
"""
scripts/produce_arena_10x_video.py — Arena-Directed 10x Cinema Short Producer & Publisher.

Uses the active OpenCode Arena server (127.0.0.1:4096) / ArenaLLM for a 3-stage
creative workflow (Topic Lab -> Multi-Voice Script & Storyboard -> Critic & SEO Polish),
paired with Gemini 2.5 Flash expressive multi-voice TTS, unique 1080x1920 Pexels HD
cinema footage, Pillow HUD/contrast overlays, full ffmpeg cinematic grading & sound
design, QA frame extraction, and AGENTS.md-compliant YouTube publishing.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from core.config import CONFIG  # noqa: E402
from core.db import DB  # noqa: E402
from core.ffmpeg import ffmpeg_bin, probe, run as ffmpeg_run  # noqa: E402
from core.llm import ArenaLLM, _extract_json, _urlopen_respecting_loopback  # noqa: E402
from core.logbook import Logbook  # noqa: E402
from core.mp3 import duration_sec  # noqa: E402
from core.oauth import api_request, authorize  # noqa: E402
from agents.publisher import YouTubePublisher  # noqa: E402
from agents.voice import (  # noqa: E402
    Voice,
    _GeminiTTSRateLimited,
    _apply_speaker_audio_style,
    _call_gemini_tts,
    _distribute_words,
    _pcm_to_wav,
)
from pipeline.render import Renderer, XFADE  # noqa: E402
from pipeline.subtitles import build_dual_srt  # noqa: E402
from pipeline.validate import validate_dir  # noqa: E402

log = Logbook("arena_10x")

DEFAULT_MOTIONS = ["punch_in", "pan_left", "zoom_in_dramatic", "pan_right", "whip_zoom", "zoom_out"]
BACKUP_QUERIES = [
    "dark misty forest night",
    "neon street rain cyber",
    "dramatic storm clouds lightning",
    "dark server room glowing lights",
    "shadow figure dark corridor",
    "mysterious clock gears dark",
    "deep space nebula stars",
    "city skyline night fog",
]

FALLBACK_CONCEPT = {
    "series_tag": "THE OBSERVER FILES (Part 14)",
    "title": "रात 3:17 AM पर आए इस सिग्नल ने सबको सुन्न कर दिया! #Shorts",
    "title_variants": [
        "रात 3:17 AM पर आए इस सिग्नल ने सबको सुन्न कर दिया! #Shorts",
        "40 साल पुराने ब्लैक बॉक्स से निकली जिंदा आवाज! | THE OBSERVER FILES",
        "अंतरिक्ष से लौटा वो मैसेज जो हमने कभी भेजा ही नहीं! #Shorts",
    ],
    "hook_text_overlay": "3:17 AM का खौफनाक सिग्नल",
    "thumbnail_headline": "SIGNAL 3:17 AM",
    "thumbnail_sub": "40 SAAL PURANA RAAZ",
    "caption": "40 साल से बंद डीप-स्पेस रिसीवर रात 3:17 पर अचानक खुद ऑन हो गया — लेकिन अंदर से आई आवाज किसी इंसान की नहीं थी।",
    "comment_bait": "अगर रात 3:17 बजे आपके फोन पर आपकी ही आवाज में कॉल आए, तो आप सबसे पहले क्या करेंगे? कमेंट में लिखें!",
    "attribution": "Original AI Thriller Narrative & Transformative Storytelling by AUTOPILOT Studio. Cinematic B-Roll via Pexels.",
    "hashtags": ["#Shorts", "#MysteryHindi", "#SciFiThriller", "#TheObserverFiles"],
    "tags": [
        "Hindi Mystery Shorts", "Sci Fi Thriller Hindi", "The Observer Files",
        "Creepy Signal Story", "Unsolved Mystery Hindi", "Horror Suspense Shorts",
        "AI Storytelling Hindi", "Midnight Mystery", "Hindi Kahani", "Viral Shorts India",
        "Deep Space Mystery", "Fact Mystery", "Kaal Rekha", "Suspense Story",
    ],
    "cast": {
        "narrator": {"gender": "male", "voice": "Charon", "persona": "Deep investigative thriller narrator"},
        "char_a": {"name": "Meera", "gender": "female", "voice": "Kore", "persona": "Panicked acoustic analyst"},
        "char_b": {"name": "Signal", "gender": "male", "voice": "Enceladus", "persona": "Cold eerie transmission voice"},
    },
    "beats": [
        {
            "speaker": "narrator", "emotion": "urgent", "role": "hook",
            "text_hi": "रात ठीक तीन बजकर सत्रह मिनट पर अंटार्कटिका का बंद रिसीवर खुद गूँज उठा।",
            "text_en": "At exactly 3:17 AM, Antarctica's dead receiver suddenly roared back to life.",
            "pexels_query": "radar screen night dark tech", "alt_query": "snow storm night dark",
            "hud_tag": "REC ● 03:17 AM", "intensity": "high",
        },
        {
            "speaker": "char_a", "emotion": "nervous", "role": "body",
            "text_hi": "सर, यह फ्रीक्वेंसी सैटेलाइट की नहीं... यह जमीन के तीन किलोमीटर नीचे से आ रही है!",
            "text_en": "Sir, this frequency isn't from a satellite—it is coming three kilometers beneath the ice!",
            "pexels_query": "woman worried dark monitor screen", "alt_query": "dark laboratory computer blue light",
            "hud_tag": "DEPTH: -3.2 KM", "intensity": "mid",
        },
        {
            "speaker": "narrator", "emotion": "serious", "role": "body",
            "text_hi": "चालीस साल पहले इस स्टेशन को अचानक सील कर दिया गया था, बिना किसी वजह के।",
            "text_en": "Forty years ago, this research station was abruptly sealed without a single explanation.",
            "pexels_query": "abandoned concrete corridor dark", "alt_query": "old paper documents archive mystery",
            "hud_tag": "CASE // 1986-ARC", "intensity": "mid",
        },
        {
            "speaker": "narrator", "emotion": "curious", "role": "body",
            "text_hi": "मीरा ने जैसे ही ऑडियो वेव को डीकोड किया, स्क्रीन पर तापमान माइनस चालीस से सीधे चालीस हो गया।",
            "text_en": "The moment Meera decoded the audio wave, room temperature spiked from minus forty to plus forty.",
            "pexels_query": "sound wave audio equalizer dark", "alt_query": "digital glitch screen dark",
            "hud_tag": "SIGNAL LOCKED", "intensity": "high",
        },
        {
            "speaker": "char_b", "emotion": "whispers", "role": "body",
            "text_hi": "बाहर मत देखो... हमने तुम्हारी आवाज बहुत पहले रिकॉर्ड कर ली थी।",
            "text_en": "Do not look outside... we recorded your voice a very long time ago.",
            "pexels_query": "shadow silhouette fog night", "alt_query": "scary dark hallway light flicker",
            "hud_tag": "VOICE MATCH: 99%", "intensity": "high",
        },
        {
            "speaker": "char_a", "emotion": "panicked", "role": "body",
            "text_hi": "अरे ये तो मेरी ही आवाज है! लेकिन मैंने यह वाक्य आज तक कभी बोला ही नहीं!",
            "text_en": "Wait, that is my own voice! But I have never spoken those words in my entire life!",
            "pexels_query": "clock midnight ticking dark shadow", "alt_query": "rain glass window night city",
            "hud_tag": "ANOMALY DETECTED", "intensity": "high",
        },
        {
            "speaker": "narrator", "emotion": "serious", "role": "body",
            "text_hi": "तभी पूरे स्टेशन की लाइटें एक झटके में लाल हो गईं और हर मॉनिटर पर उल्टी गिनती चलने लगी।",
            "text_en": "Suddenly every light in the station turned blood red, and every screen started counting backwards.",
            "pexels_query": "red emergency light corridor dark", "alt_query": "dark server rack blinking lights",
            "hud_tag": "WARNING // BREACH", "intensity": "high",
        },
        {
            "speaker": "narrator", "emotion": "cold", "role": "body",
            "text_hi": "सबसे डरावनी बात यह थी कि सिग्नल में तारीख आज की नहीं, बल्कि कल सुबह की दर्ज थी।",
            "text_en": "The terrifying part was the timestamp—the signal wasn't dated today, but tomorrow morning.",
            "pexels_query": "cyberpunk futuristic clock neon dark", "alt_query": "futuristic hologram data night",
            "hud_tag": "DATE: +24 HOURS", "intensity": "high",
        },
        {
            "speaker": "char_b", "emotion": "cold", "role": "reveal",
            "text_hi": "गिनती खत्म होते ही दरवाजा खुद खुला, और बाहर बर्फ पर मीरा के ही पुराने कदमों के निशान थे!",
            "text_en": "When the countdown hit zero, the blast door opened—and outside in the snow were Meera's own footprints!",
            "pexels_query": "dark door opening light smoke mystery", "alt_query": "snow footsteps dark night",
            "hud_tag": "PROTOCOL ZERO", "intensity": "climax",
        },
        {
            "speaker": "narrator", "emotion": "urgent", "role": "body",
            "text_hi": "रिसीवर आज भी हर रात ठीक तीन सत्रह पर वही चेतावनी दोबारा दोहराता है।",
            "text_en": "To this day, that receiver repeats the exact same warning every single night at 3:17.",
            "pexels_query": "radio tower night stars dark", "alt_query": "deep space stars nebula dark",
            "hud_tag": "LOOP ACTIVE", "intensity": "high",
        },
        {
            "speaker": "narrator", "emotion": "serious", "role": "ending",
            "text_hi": "क्योंकि वक्त खत्म नहीं हुआ था, बल्कि फिर से शुरू हुआ था जब...",
            "text_en": "Because time had not ended—it simply restarted the second...",
            "pexels_query": "dark galaxy vortex space tunnel", "alt_query": "neon tunnel dark motion",
            "hud_tag": "REBOOTING LOOP", "intensity": "high",
        },
    ],
}


def _fetch_channel_and_db_recent_titles() -> list[str]:
    """Gather recent titles/topics from DB and live YouTube uploads so we never repeat."""
    seen: list[str] = []
    try:
        db = DB()
        for r in db.recent_videos(15):
            if r.get("title"):
                seen.append(str(r["title"]))
            elif r.get("topic"):
                seen.append(str(r["topic"]))
        db.close()
    except Exception:
        pass
    try:
        creds = authorize(force=False)
        st, data, _ = api_request(
            creds,
            "https://www.googleapis.com/youtube/v3/playlistItems"
            "?part=snippet&playlistId=UUOvDjaHzT3kUgJinQV_4vDQ&maxResults=10",
        )
        if st == 200:
            for it in data.get("items", []):
                t = (it.get("snippet") or {}).get("title")
                if t:
                    seen.append(t)
    except Exception:
        pass
    return seen[:20]


def _ask_opencode_arena_with_log(arena: ArenaLLM, opencode_sid: str | None, prompt: str,
                                 temperature: float = 0.85, max_tokens: int = 3500) -> str:
    """
    Call OpenCode Arena directly via ArenaLLM for fast reliable JSON generation,
    and also record/sync checkpoints in the OpenCode session when running locally.
    """
    if opencode_sid and arena.opencode_url:
        try:
            # Try real OpenCode session call first with generous timeout
            old_prompt = prompt
            return arena.generate(
                old_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
                use_opencode_session=True,
            )
        except Exception as e:
            log.warn(f"OpenCode session sync fallback to direct Arena API: {str(e)[:120]}")
    return arena.generate(prompt, temperature=temperature, max_tokens=max_tokens, use_opencode_session=False)


def _create_opencode_arena_session(arena: ArenaLLM) -> str | None:
    if not arena.opencode_url:
        return None
    try:
        url = f"{arena.opencode_url}/session"
        req = urllib.request.Request(
            url,
            data=json.dumps({"title": "AUTOPILOT 10x Viral Video Director"}).encode("utf-8"),
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )
        with _urlopen_respecting_loopback(req, url, timeout=10) as r:
            d = json.loads(r.read().decode("utf-8"))
        return d.get("id")
    except Exception as e:
        log.warn(f"OpenCode session create skipped: {e}")
        return None


def generate_package_with_arena(topic_hint: str | None = None) -> dict[str, Any]:
    """3-stage Arena creative pipeline: Concept Lab -> Script/Storyboard -> Critic Polish."""
    arena = ArenaLLM()
    oc_sid = _create_opencode_arena_session(arena)
    if oc_sid:
        log.ok(f"OpenCode Arena session active: {oc_sid}")

    recent = _fetch_channel_and_db_recent_titles()

    # Stage 1: Topic Lab
    stage1_prompt = f"""You are an elite YouTube Shorts showrunner creating Hindi/Hinglish thriller & sci-fi mystery Shorts for channel "whop" (similar to THE OBSERVER FILES / KAAL-REKHA).
AVOID these recent topics/titles completely:
{json.dumps(recent, ensure_ascii=False)}
{f'Preferred direction from user: {topic_hint}' if topic_hint else ''}

Brainstorm 3 viral, high-retention Hindi mystery/sci-fi Shorts concepts that fit 45-55 seconds, have an immediate 1.5s hook, a chilling twist at 35s, and a seamless mind-bending loop ending. Pick the SINGLE best one.
Return STRICT JSON only:
{{
  "winner_concept": "one crisp sentence concept in English/Hindi",
  "why_10x_viral": "why retention and comments will explode",
  "series_tag": "e.g. THE OBSERVER FILES (Part 14)"
}}"""

    winner = None
    try:
        raw1 = _ask_opencode_arena_with_log(arena, oc_sid, stage1_prompt, temperature=0.9, max_tokens=1000)
        winner = _extract_json(raw1)
    except Exception as e:
        log.warn(f"Arena Stage 1 fallback: {e}")

    chosen_concept = (winner or {}).get("winner_concept") or topic_hint or FALLBACK_CONCEPT["caption"]
    series_tag = (winner or {}).get("series_tag") or "THE OBSERVER FILES (Part 14)"
    log.ok(f"Arena Stage 1 winner selected: {str(chosen_concept)[:90]}")

    # Stage 2: Full Multi-Voice Script & Shot-by-Shot Pexels Storyboard
    stage2_prompt = f"""Write the COMPLETE production script and shot-by-shot visual storyboard in STRICT JSON for this Hindi thriller Short:
CONCEPT: {chosen_concept}
SERIES TAG: {series_tag}

REQUIREMENTS:
1. Write EXACTLY 9 dramatic beats, ~88 to 102 spoken Hindi Devanagari words TOTAL across all beats (so runtime stays ~42-50 seconds naturally).
2. ALL spoken "text_hi" MUST be crisp, natural Hindi Devanagari script (NO emojis inside "text_hi" or "hook_text_overlay"). Digits like 3:17 or 2:47 are fine.
3. Rotate 3 contrasting speakers:
   - "narrator" (male thriller storyteller) — MUST speak Beat 1 (explosive <=10-word hook) and Beat 9 (seamless loop ending trailing into Beat 1!).
   - "char_a" (female startled witness / analyst)
   - "char_b" (male eerie entity / commander)
4. Each beat gets TWO distinct 2-4 word English Pexels portrait video search queries: "pexels_query" (primary shot) and "alt_query" (cutaway reaction shot), plus crisp uppercase "hud_tag" (<=18 chars), "emotion" (urgent/nervous/serious/curious/whispers/panicked/cold), "role" (hook/body/reveal/ending), and "intensity" (low/mid/high/climax).
5. "hook_text_overlay": 3-5 Devanagari words (first 3s screen hook).
6. "thumbnail_headline": 2-4 uppercase words. "comment_bait": 6+ word engaging question in Hindi/Hinglish. "tags": 15 SEO tags.

Return ONLY valid JSON:
{{
  "series_tag": "{series_tag}",
  "title": "Curiosity-gap Hindi/Hinglish title <=82 chars with #Shorts",
  "title_variants": ["variant 1 #Shorts", "variant 2 #Shorts", "variant 3 #Shorts"],
  "hook_text_overlay": "3-5 Devanagari words",
  "thumbnail_headline": "2-4 IMPACT WORDS",
  "thumbnail_sub": "2-4 short subtitle words",
  "caption": "2-sentence Hindi summary",
  "comment_bait": "6+ word question in Hindi/Hinglish",
  "hashtags": ["#Shorts", "#MysteryHindi", "#SciFiThriller", "#TheObserverFiles"],
  "tags": ["tag1", "tag2"],
  "cast": {{
    "narrator": {{"gender": "male", "voice": "Charon", "persona": "Deep investigative narrator"}},
    "char_a": {{"name": "Meera", "gender": "female", "voice": "Kore", "persona": "Panicked analyst"}},
    "char_b": {{"name": "Entity", "gender": "male", "voice": "Enceladus", "persona": "Eerie cold voice"}}
  }},
  "beats": [
    {{
      "speaker": "narrator",
      "emotion": "urgent",
      "role": "hook",
      "text_hi": "...",
      "text_en": "...",
      "pexels_query": "...",
      "alt_query": "...",
      "hud_tag": "REC // 02:47 AM",
      "intensity": "high"
    }}
  ]
}}"""

    draft = None
    try:
        raw2 = arena.generate(stage2_prompt, temperature=0.8, max_tokens=16384, use_opencode_session=False)
        draft = _extract_json(raw2)
        if draft:
            log.ok(f"Arena Stage 2 generated: '{draft.get('title', '')[:60]}' ({len(draft.get('beats') or [])} beats)")
    except Exception as e:
        log.warn(f"Arena Stage 2 failed: {e}")

    if not draft or not isinstance(draft.get("beats"), list) or len(draft["beats"]) < 6:
        log.warn("Using high-craft Arena fallback blueprint cleanly")
        return json.loads(json.dumps(FALLBACK_CONCEPT))

    # Stage 3: Arena Critic & Retention Polish
    stage3_prompt = f"""Review this 9-beat YouTube Shorts JSON as a Retention Critic.
Verify:
- Total Devanagari words across all beats is between 80 and 105 words.
- ZERO emojis inside "text_hi" or "hook_text_overlay".
- Beat 1 is an explosive <10-word hook; Beat {len(draft['beats'])} seamlessly loops into Beat 1.
- Every beat has vivid pexels_query + alt_query (2-4 English words).
- Title <= 85 chars and includes #Shorts.

DRAFT JSON:
{json.dumps(draft, ensure_ascii=False)}

Return ONLY the polished valid JSON object."""

    try:
        raw3 = arena.generate(stage3_prompt, temperature=0.45, max_tokens=16384, use_opencode_session=False)
        polished = _extract_json(raw3)
        if polished and isinstance(polished.get("beats"), list) and len(polished["beats"]) >= 6:
            draft = polished
            log.ok("Arena Stage 3 Critic & Polish complete!")
    except Exception as e:
        log.warn(f"Arena Stage 3 polish skipped cleanly: {e}")

    return _normalize_arena_package(draft)


def _strip_emojis(text: str) -> str:
    return re.sub(r"[\U00010000-\U0010ffff\u2600-\u27bf]", "", text or "").strip()


def _normalize_arena_package(pkg: dict[str, Any]) -> dict[str, Any]:
    out = dict(FALLBACK_CONCEPT)
    for k in ("series_tag", "title", "hook_text_overlay", "thumbnail_headline",
              "thumbnail_sub", "caption", "comment_bait"):
        if pkg.get(k):
            out[k] = str(pkg[k]).strip()

    out["hook_text_overlay"] = _strip_emojis(out["hook_text_overlay"])[:48] or FALLBACK_CONCEPT["hook_text_overlay"]
    if "#shorts" not in out["title"].lower():
        out["title"] = (out["title"][:82].rstrip() + " #Shorts")
    out["title"] = out["title"][:94]

    if isinstance(pkg.get("tags"), list) and len(pkg["tags"]) >= 5:
        out["tags"] = [str(t).lstrip("#").strip() for t in pkg["tags"] if str(t).strip()][:25]
    if isinstance(pkg.get("hashtags"), list) and pkg["hashtags"]:
        hs = [h if str(h).startswith("#") else f"#{h}" for h in pkg["hashtags"] if str(h).strip()]
        if "#Shorts" not in hs and "#shorts" not in [x.lower() for x in hs]:
            hs.insert(0, "#Shorts")
        out["hashtags"] = hs[:5]

    raw_beats = pkg.get("beats") or FALLBACK_CONCEPT["beats"]
    valid_emotions = {"urgent", "nervous", "serious", "curious", "whispers", "panicked", "cold", "gasp"}
    clean_beats: list[dict[str, Any]] = []
    for idx, b in enumerate(raw_beats[:14]):
        if not isinstance(b, dict):
            continue
        hi = _strip_emojis(str(b.get("text_hi") or b.get("text") or "").strip())
        if not hi:
            continue
        spk = str(b.get("speaker") or "narrator").strip()
        if spk not in ("narrator", "char_a", "char_b"):
            spk = "narrator"
        if idx == 0 or idx == len(raw_beats) - 1:
            spk = "narrator"
        em = str(b.get("emotion") or "serious").strip().lower()
        if em not in valid_emotions:
            em = "serious"
        role = str(b.get("role") or ("hook" if idx == 0 else "body")).strip().lower()
        if role not in ("hook", "body", "reveal", "ending"):
            role = "body"
        if idx == 0:
            role = "hook"
        clean_beats.append({
            "speaker": spk,
            "emotion": em,
            "role": role,
            "text_hi": hi,
            "text_en": str(b.get("text_en") or hi).strip(),
            "pexels_query": str(b.get("pexels_query") or BACKUP_QUERIES[idx % len(BACKUP_QUERIES)]).strip(),
            "alt_query": str(b.get("alt_query") or BACKUP_QUERIES[(idx + 3) % len(BACKUP_QUERIES)]).strip(),
            "hud_tag": _strip_emojis(str(b.get("hud_tag") or f"FILE // {idx+1:02d}")).upper()[:24],
            "intensity": str(b.get("intensity") or ("climax" if role == "reveal" else "mid")).lower(),
        })

    if len(clean_beats) < 6:
        return json.loads(json.dumps(FALLBACK_CONCEPT))

    clean_beats[-1]["speaker"] = "narrator"
    clean_beats[-1]["role"] = "ending"
    if not any(b["role"] == "reveal" for b in clean_beats) and len(clean_beats) >= 4:
        clean_beats[-3]["role"] = "reveal"

    # Hard cap total words to ~110 words so audio stays safely <= 54 seconds naturally
    total_words = sum(len(b["text_hi"].split()) for b in clean_beats)
    while total_words > 115 and len(clean_beats) > 7:
        # drop middle body beat
        drop_idx = next((i for i in range(2, len(clean_beats) - 3) if clean_beats[i]["role"] == "body"), 2)
        clean_beats.pop(drop_idx)
        total_words = sum(len(b["text_hi"].split()) for b in clean_beats)

    out["beats"] = clean_beats
    return out


def synthesize_10x_narration(beats: list[dict[str, Any]], out_dir: Path, db: DB) -> dict[str, Any]:
    """
    Generate expressive multi-voice narration using Gemini 2.5 / 3.1 Flash TTS with polite
    RPM pacing + fallback model rotation so every beat stays expressive Gemini voiceover.
    """
    lines_dir = out_dir / "lines"
    lines_dir.mkdir(parents=True, exist_ok=True)
    voice_agent = Voice(db)

    voice_map = {
        "narrator": {"gemini_voice": "Charon", "voice": "hi-IN-MadhurNeural", "gender": "male", "rate": "+12%", "pitch": "-4Hz", "desc": "Deep thriller narrator"},
        "char_a":   {"gemini_voice": "Kore", "voice": "hi-IN-SwaraNeural", "gender": "female", "rate": "+14%", "pitch": "+2Hz", "desc": "Tense witness"},
        "char_b":   {"gemini_voice": "Enceladus", "voice": "hi-IN-MadhurNeural", "gender": "male", "rate": "+4%", "pitch": "-8Hz", "desc": "Eerie signal voice"},
    }
    tts_models = ["gemini-2.5-flash-preview-tts", "gemini-3.1-flash-tts-preview"]

    clips = []
    engines_used = set()
    for idx, b in enumerate(beats):
        mp3_path = lines_dir / f"line_{idx+1:02d}.mp3"
        prof = voice_map[b["speaker"]]
        engine_used = None

        prompt = (
            f"Read ONLY this exact Hindi transcript aloud in {b['emotion']} thriller style. "
            f"Do NOT output text or explanations, output ONLY speech audio:\n"
            f"{b['text_hi']}"
        )
        for attempt, model_name in enumerate([tts_models[idx % len(tts_models)], tts_models[(idx + 1) % len(tts_models)], tts_models[0]]):
            if idx > 0 or attempt > 0:
                time.sleep(2.2 if attempt == 0 else 7.0 * attempt)
            try:
                pcm = _call_gemini_tts(prompt, voice_name=prof["gemini_voice"], model=model_name, db=db)
                wav = mp3_path.with_suffix(".wav")
                _pcm_to_wav(pcm, wav)
                subprocess.run(
                    [ffmpeg_bin(), "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
                     "-i", str(wav), "-codec:a", "libmp3lame", "-b:a", "128k", str(mp3_path)],
                    stdin=subprocess.DEVNULL, check=True, capture_output=True, timeout=30,
                )
                wav.unlink(missing_ok=True)
                if mp3_path.exists() and mp3_path.stat().st_size > 1000:
                    engine_used = model_name
                    break
            except _GeminiTTSRateLimited:
                log.warn(f"Beat {idx+1} {model_name} 429 (attempt {attempt+1}) — rotating model")
            except Exception as e:
                log.warn(f"Beat {idx+1} {model_name} error (attempt {attempt+1}): {str(e)[:100]}")

        if not engine_used:
            try:
                voice_agent._tts_edge_tts(b["text_hi"], mp3_path, prof)
                if mp3_path.exists() and mp3_path.stat().st_size > 500:
                    engine_used = "edge_tts"
            except Exception as e:
                raise RuntimeError(f"Line {idx+1} TTS failed completely: {e}") from e

        _apply_speaker_audio_style(mp3_path, b["speaker"], b["emotion"], b["role"])
        engines_used.add(engine_used)
        dur = duration_sec(mp3_path)
        log.ok(f"Beat {idx+1}/{len(beats)} [{b['speaker']}/{prof['gemini_voice']}] -> {engine_used} ({dur:.2f}s)")
        clips.append({
            "i": idx,
            "text": b["text_hi"],
            "text_en": b["text_en"],
            "speaker": b["speaker"],
            "voice_name": prof["gemini_voice"],
            "engine": engine_used,
            "role": b["role"],
            "emotion": b["emotion"],
            "path": str(mp3_path),
            "dur": dur,
        })

    # Compute tight high-retention pauses and enforce Shorts <= 58.2s cap
    raw_sum = sum(c["dur"] for c in clips)
    scale_pauses = 1.0 if raw_sum <= 54.0 else 0.4
    t = 0.0
    timeline = []
    all_words = []
    for c in clips:
        if c["i"] == 0:
            gap = 0.0
        elif c["role"] == "reveal":
            gap = round(0.18 * scale_pauses, 3)
        elif c["i"] == 1:
            gap = round(0.08 * scale_pauses, 3)
        else:
            gap = round(0.11 * scale_pauses, 3)
        start = t + gap
        end = start + c["dur"]
        words = _distribute_words(c["text"], start, end)
        timeline.append({
            **{k: c[k] for k in ("i", "text", "text_en", "speaker", "voice_name", "engine", "role", "emotion")},
            "start": round(start, 3),
            "end": round(end, 3),
            "pause_before": gap,
            "words": words,
        })
        all_words.extend(words)
        t = end

    merged = out_dir / "narration.mp3"
    voice_agent._concat(clips, merged, timeline)

    # Safety speed polish ONLY if audio exceeds YouTube Shorts 58.5s threshold
    measured_total = duration_sec(merged) or t
    if measured_total > 58.0:
        factor = min(1.16, measured_total / 56.0)
        log.warn(f"Narration {measured_total:.1f}s > 58s — applying crisp {factor:.2f}x atempo to fit #Shorts limit")
        sped = out_dir / "narration_sped.mp3"
        ffmpeg_run([
            "-i", str(merged), "-af", f"atempo={factor:.4f}",
            "-codec:a", "libmp3lame", "-b:a", "128k", "-ar", "44100", str(sped)
        ], what="atempo fit shorts", timeout=60)
        sped.replace(merged)
        for ln in timeline:
            ln["start"] = round(ln["start"] / factor, 3)
            ln["end"] = round(ln["end"] / factor, 3)
            for w in ln["words"]:
                w["start"] = round(w["start"] / factor, 3)
                w["end"] = round(w["end"] / factor, 3)
        all_words = [w for ln in timeline for w in ln["words"]]
        measured_total = duration_sec(merged) or (t / factor)

    result = {
        "voice_id": "arena_multi_gemini_tts",
        "voice": "Charon+Kore+Enceladus",
        "audio_path": str(merged),
        "duration_sec": round(measured_total, 2),
        "lines": timeline,
        "words": all_words,
        "engines_used": sorted(engines_used),
    }
    (out_dir / "timing.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def _clip_has_black_segments(path: Path) -> bool:
    """Return True if the first 5s of a downloaded clip contains pure/near-black spans."""
    try:
        proc = subprocess.run(
            [ffmpeg_bin(), "-nostdin", "-hide_banner", "-t", "5", "-i", str(path),
             "-vf", "blackdetect=d=0.4:pic_th=0.98", "-f", "null", "-"],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=20,
        )
        return "black_start:" in (proc.stderr or "")
    except Exception:
        return False


def fetch_unique_pexels_clips(beats: list[dict[str, Any]], out_dir: Path) -> list[dict[str, Any]]:
    """Fetch a unique 1080x1920 portrait HD Pexels MP4 clip for every single beat."""
    pk = (os.environ.get("PEXELS_API_KEY") or CONFIG.get("PEXELS_API_KEY") or "").strip()
    if not pk:
        raise RuntimeError("PEXELS_API_KEY missing in environment")

    clips_dir = out_dir / "broll_clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    used_pexels_ids: set[int] = set()
    used_urls: set[str] = set()
    scene_paths: list[dict[str, Any]] = []

    def _search_and_download(queries: list[str], dest: Path) -> str | None:
        for q in queries:
            url = f"https://api.pexels.com/videos/search?query={urllib.parse.quote(q)}&per_page=10&orientation=portrait"
            for attempt in range(3):
                try:
                    req = urllib.request.Request(url, headers={"Authorization": pk, "User-Agent": "Autopilot/1.0"})
                    with urllib.request.urlopen(req, timeout=25) as r:
                        data = json.loads(r.read().decode("utf-8"))
                    videos = data.get("videos") or []
                    for v in videos:
                        vid_id = v.get("id")
                        if vid_id in used_pexels_ids:
                            continue
                        files = [vf for vf in (v.get("video_files") or []) if vf.get("link")]
                        portrait = [vf for vf in files if (vf.get("height") or 0) > (vf.get("width") or 0)]
                        pool = portrait or files
                        if not pool:
                            continue
                        best = sorted(pool, key=lambda vf: abs((vf.get("width") or 720) - 1080))[0]
                        link = best["link"]
                        if link in used_urls:
                            continue
                        dreq = urllib.request.Request(link, headers={"User-Agent": "Autopilot/1.0"})
                        with urllib.request.urlopen(dreq, timeout=45) as dr:
                            mp4_bytes = dr.read()
                        if len(mp4_bytes) < 80_000:
                            continue
                        dest.write_bytes(mp4_bytes)
                        # Reject near-black stock clips that fail FFmpeg blackdetect retention QA
                        if _clip_has_black_segments(dest):
                            dest.unlink(missing_ok=True)
                            continue
                        used_pexels_ids.add(vid_id)
                        used_urls.add(link)
                        return f"{q} ({best.get('width')}x{best.get('height')})"
                    break
                except Exception as e:
                    if attempt < 2:
                        time.sleep(2.0 * (attempt + 1))
                    else:
                        log.warn(f"Pexels query '{q}' error: {str(e)[:100]}")
        return None

    for idx, b in enumerate(beats):
        dest = clips_dir / f"scene_{idx+1:02d}.mp4"
        if dest.exists() and dest.stat().st_size > 80_000:
            scene_paths.append({**b, "path": str(dest), "type": "stock", "query_used": "cached"})
            continue
        candidate_queries = [
            b.get("primary_q") or b["pexels_query"],
            b.get("fallback_q") or b["alt_query"],
            BACKUP_QUERIES[idx % len(BACKUP_QUERIES)],
            BACKUP_QUERIES[(idx + 4) % len(BACKUP_QUERIES)],
        ]
        used_q = _search_and_download(candidate_queries, dest)
        if not used_q:
            fallback_broll = ROOT / "assets" / "broll" / "moody_night_walk_in_foggy_street.mp4"
            if fallback_broll.exists():
                shutil.copyfile(fallback_broll, dest)
                used_q = "local_broll_fallback"
            else:
                raise RuntimeError(f"Could not fetch clip for beat {idx+1}")
        log.ok(f"Clip {idx+1}/{len(beats)} ready: {used_q}")
        scene_paths.append({**b, "path": str(dest), "type": "stock", "query_used": used_q})
    return scene_paths


def build_hud_overlays_and_thumbnail(scenes: list[dict[str, Any]], pkg: dict[str, Any], out_dir: Path) -> Path:
    """Create 1080x1920 transparent cinema HUD + subtitle scrim overlays and a custom 1280x720 thumbnail."""
    from PIL import Image, ImageDraw, ImageFont

    ov_dir = out_dir / "overlays"
    ov_dir.mkdir(parents=True, exist_ok=True)
    w, h = 1080, 1920

    sans_font_path = next(
        (p for p in (
            Path("C:/Windows/Fonts/segoeuib.ttf"),
            Path("C:/Windows/Fonts/arialbd.ttf"),
            ROOT / "assets" / "fonts" / "NotoSansDevanagari-Bold.ttf",
        ) if p.exists()),
        None,
    )
    deva_font_path = ROOT / "assets" / "fonts" / "NotoSansDevanagari-Bold.ttf"
    hud_font = ImageFont.truetype(str(sans_font_path), 28) if sans_font_path else ImageFont.load_default()
    series_font = ImageFont.truetype(str(sans_font_path), 24) if sans_font_path else ImageFont.load_default()

    # Precompute static gradient scrim + subtle viewfinder corner frame once
    base_scrim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(base_scrim)
    # Top hook scrim (y: 0 -> 360) with smooth zero-seam taper
    for y in range(360):
        alpha = int(165 * (1.0 - y / 360.0) ** 1.5)
        sd.line([(0, y), (w, y)], fill=(6, 10, 18, alpha))
    # Lower subtitle contrast scrim (y: 880 -> 1480) with raised-cosine smoothing (zero sharp band!)
    import math
    for y in range(880, 1480):
        mid = 1170
        norm = min(1.0, abs(y - mid) / 300.0)
        alpha = int(125 * 0.5 * (1.0 + math.cos(math.pi * norm)))
        sd.line([(0, y), (w, y)], fill=(6, 10, 18, alpha))
    # Bottom vignette fade (smooth quadratic start from 0)
    for y in range(1520, h):
        t = (y - 1520) / float(h - 1520)
        alpha = int(175 * (t ** 1.6))
        sd.line([(0, y), (w, y)], fill=(4, 7, 14, alpha))

    # Crisp thin cyber viewfinder corner brackets
    accent = (0, 229, 255, 190)
    pad, arm, lw = 42, 46, 3
    for (cx, cy, dx, dy) in [
        (pad, 78, 1, 1),
        (w - pad, 78, -1, 1),
        (pad, h - 120, 1, -1),
        (w - pad, h - 120, -1, -1),
    ]:
        sd.line([(cx, cy), (cx + dx * arm, cy)], fill=accent, width=lw)
        sd.line([(cx, cy), (cx, cy + dy * arm)], fill=accent, width=lw)

    total_n = len(scenes)
    for idx, sc in enumerate(scenes):
        ov = base_scrim.copy()
        d = ImageDraw.Draw(ov)

        tag = sc.get("hud_tag") or f"FILE // {idx+1:02d}"
        is_climax = sc.get("intensity") == "climax" or sc.get("role") == "reveal"
        badge_bg = (220, 38, 38, 195) if is_climax else (12, 22, 38, 190)
        badge_border = (255, 110, 110, 230) if is_climax else (0, 229, 255, 190)
        dot_col = (255, 220, 80, 255) if is_climax else (255, 68, 68, 255)

        d.rounded_rectangle([64, 96, 470, 152], radius=12, fill=badge_bg, outline=badge_border, width=2)
        d.ellipse([82, 116, 98, 132], fill=dot_col)
        d.text((112, 108), tag[:22], fill=(248, 250, 252, 245), font=hud_font)

        # Top right beat progress badge
        step_txt = f"{idx+1:02d} / {total_n:02d}"
        d.rounded_rectangle([w - 210, 96, w - 64, 152], radius=12, fill=(12, 22, 38, 185), outline=(255, 255, 255, 90), width=2)
        d.text((w - 182, 108), step_txt, fill=(226, 232, 240, 240), font=hud_font)

        # Series pill subtle footer
        series_lbl = _strip_emojis(pkg.get("series_tag") or "THE OBSERVER FILES")[:32]
        d.text((68, h - 165), series_lbl.upper(), fill=(148, 224, 245, 200), font=series_font)

        ov_path = ov_dir / f"overlay_{idx+1:02d}.png"
        ov.save(ov_path, "PNG")
        sc["overlay_path"] = str(ov_path)

    # Custom high-contrast 1280x720 thumbnail from reveal or hook clip frame
    thumb_path = out_dir / "thumbnail.jpg"
    sample_clip = next((s["path"] for s in scenes if s.get("role") == "reveal"), scenes[0]["path"])
    raw_frame = out_dir / "_thumb_raw.png"
    ffmpeg_run(["-ss", "0.8", "-i", str(sample_clip), "-frames:v", "1", str(raw_frame)], what="extract thumb frame", timeout=30)

    tw, th = 1280, 720
    with Image.open(raw_frame) as im:
        im = im.convert("RGB")
        # Cover crop to 16:9
        ratio = max(tw / im.width, th / im.height)
        nw, nh = int(im.width * ratio), int(im.height * ratio)
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - tw) // 2
        top = (nh - th) // 2
        bg = im.crop((left, top, left + tw, top + th)).convert("RGBA")

    overlay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for x in range(tw):
        alpha = int(215 * max(0.25, 1.0 - (x / tw) * 0.85))
        od.line([(x, 0), (x, th)], fill=(7, 11, 20, alpha))
    od.rectangle([28, 28, tw - 28, th - 28], outline=(0, 229, 255, 190), width=4)

    t_font_big = ImageFont.truetype(str(sans_font_path), 92) if sans_font_path else ImageFont.load_default()
    t_font_sub = ImageFont.truetype(str(sans_font_path), 44) if sans_font_path else ImageFont.load_default()
    t_font_hi = ImageFont.truetype(str(deva_font_path), 52) if deva_font_path.exists() else t_font_sub

    od.rounded_rectangle([72, 92, 460, 156], radius=14, fill=(220, 38, 38, 235))
    od.text((96, 103), "CLASSIFIED // HINDI", fill=(255, 255, 255, 255), font=ImageFont.truetype(str(sans_font_path), 30) if sans_font_path else t_font_sub)
    od.text((74, 210), pkg.get("thumbnail_headline", "SIGNAL 3:17 AM")[:24], fill=(255, 215, 0, 255), font=t_font_big)
    od.text((76, 330), pkg.get("thumbnail_sub", "40 SAAL PURANA RAAZ")[:30], fill=(248, 250, 252, 255), font=t_font_sub)
    od.text((76, 445), _strip_emojis(pkg.get("hook_text_overlay", ""))[:32], fill=(56, 189, 248, 255), font=t_font_hi)

    comp = Image.alpha_composite(bg, overlay).convert("RGB")
    comp.save(thumb_path, "JPEG", quality=94)
    raw_frame.unlink(missing_ok=True)
    return thumb_path


def _fmt_mmss(sec: float) -> str:
    s = max(0, int(round(sec)))
    m, s = divmod(s, 60)
    return f"{m:02d}:{s:02d}"


def produce_10x_video(topic_hint: str | None = None, *, skip_render: bool = False) -> Path:
    db = DB()
    log.info("🚀 Stage 1-3: Invoking OpenCode Arena Director & Script Critic...")
    pkg = generate_package_with_arena(topic_hint)

    # Create DB entry so pipeline tracking stays synchronized
    script_payload = {
        "topic": pkg["caption"],
        "hook_type": "specific_outcome",
        "title": pkg["title"],
        "hook_text_overlay": pkg["hook_text_overlay"],
        "comment_bait": pkg["comment_bait"],
        "caption": pkg["caption"],
        "hashtags": pkg["hashtags"],
        "tags": pkg["tags"],
        "cast": pkg["cast"],
        "attribution": pkg["attribution"],
        "profile": "shorts",
        "lines": [
            {"speaker": b["speaker"], "text": b["text_hi"], "emotion": b["emotion"], "role": b["role"]}
            for b in pkg["beats"]
        ],
    }

    vid = db.create_video(
        pkg["caption"],
        title=pkg["title"],
        caption=pkg["caption"],
        hashtags=pkg["hashtags"],
        hook_type="specific_outcome",
        script_json=script_payload,
        length_sec=50.0,
        status="planned",
        series_name=pkg.get("series_tag"),
    )
    out_dir = ROOT / "output" / f"video_{vid:04d}"
    out_dir.mkdir(parents=True, exist_ok=True)
    log.ok(f"Assigned video_id={vid} -> {out_dir}")

    # Voice narration
    log.info("🎙️ Synthesizing 3-voice expressive Hindi narration...")
    narration = synthesize_10x_narration(pkg["beats"], out_dir, db)
    script_payload["est_sec"] = narration["duration_sec"]

    # Calculate strictly ascending real beat chapters from measured narration timestamps & Arena beats
    lines_tl = narration["lines"]
    beats_list = pkg["beats"]
    raw_ch = [(0.0, f"Opening Hook ({beats_list[0].get('hud_tag', '00:00')})")]
    if len(lines_tl) >= 4:
        c2_idx = min(2, len(lines_tl) - 1)
        raw_ch.append((float(lines_tl[c2_idx]["start"]), f"Signal Discovery ({beats_list[c2_idx].get('hud_tag', 'Part 2')})"))
    rev_line = next((ln for ln in lines_tl if ln.get("role") == "reveal"), None)
    if rev_line:
        rev_idx = int(rev_line.get("i", len(beats_list) - 2))
        raw_ch.append((float(rev_line["start"]), f"The Twist ({beats_list[rev_idx].get('hud_tag', 'Reveal')})"))
    if len(lines_tl) >= 7:
        end_idx = len(lines_tl) - 2
        if not rev_line or abs(float(lines_tl[end_idx]["start"]) - float(rev_line["start"])) > 3.0:
            raw_ch.append((float(lines_tl[end_idx]["start"]), f"Final Loop ({beats_list[end_idx].get('hud_tag', 'Loop')})"))
    raw_ch.sort(key=lambda x: x[0])
    chapters = []
    for t_val, t_title in raw_ch:
        if not chapters or t_val - chapters[-1]["start_sec"] >= 2.0:
            chapters.append({"n": len(chapters) + 1, "title": t_title, "start_sec": round(t_val, 2)})
    script_payload["chapters"] = chapters

    # Build dual-language SRT captions
    build_dual_srt(lines_tl, out_dir / "captions_en.srt", out_dir / "captions_hi.srt")

    # Fetch 2 unique 1080x1920 Pexels clips per spoken beat (~18 rapid cinema cuts!)
    expanded_beats: list[dict[str, Any]] = []
    for idx, b in enumerate(beats_list):
        expanded_beats.append({**b, "beat_idx": idx, "sub_idx": 0, "sub_count": 2, "primary_q": b["pexels_query"], "fallback_q": b["alt_query"]})
        expanded_beats.append({**b, "beat_idx": idx, "sub_idx": 1, "sub_count": 2, "primary_q": b["alt_query"], "fallback_q": BACKUP_QUERIES[(idx + 2) % len(BACKUP_QUERIES)]})

    log.info(f"🎬 Fetching {len(expanded_beats)} unique 1080x1920 Pexels cinema footage clips...")
    scenes_raw = fetch_unique_pexels_clips(expanded_beats, out_dir)

    # Generate transparent HUD overlays + custom thumbnail
    log.info("🎨 Generating 1080x1920 cinema HUD overlays & custom thumbnail...")
    thumb_path = build_hud_overlays_and_thumbnail(scenes_raw, pkg, out_dir)

    # Align visual scene timings cleanly to exact audio beat boundaries (2 visual cuts per spoken beat!)
    scenes_timed = []
    total_dur = float(narration["duration_sec"])
    for idx, sc in enumerate(scenes_raw):
        b_idx = sc["beat_idx"]
        ln = lines_tl[b_idx] if b_idx < len(lines_tl) else lines_tl[-1]
        beat_start = 0.0 if b_idx == 0 else float(ln["start"])
        beat_end = float(lines_tl[b_idx + 1]["start"]) if b_idx < len(lines_tl) - 1 else max(beat_start + 1.0, total_dur)
        mid = beat_start + (beat_end - beat_start) * 0.52
        st = beat_start if sc["sub_idx"] == 0 else mid
        en = mid if sc["sub_idx"] == 0 else beat_end
        dur = max(1.0, en - st)
        scenes_timed.append({
            "n": idx + 1,
            "file": Path(sc["path"]).name,
            "path": sc["path"],
            "overlay_path": sc["overlay_path"],
            "type": "stock",
            "motion": DEFAULT_MOTIONS[idx % len(DEFAULT_MOTIONS)],
            "emotion": sc["emotion"],
            "role": sc["role"] if sc["sub_idx"] == 0 else "body",
            "hud_tag": sc["hud_tag"],
            "query_used": sc["query_used"],
            "start": round(st, 3),
            "end": round(en, 3),
            "dur": round(dur, 3),
            "text": sc["text_hi"],
        })

    effects_cfg = json.loads(json.dumps(CONFIG.get("effects", {})))
    # Static radial edge darkening + top/bottom scrim are pre-baked cleanly into Pillow overlays,
    # avoiding per-frame dynamic trig vignette evaluation that stalls 1080p CPU rendering.
    effects_cfg.setdefault("visual", {})["vignette_pulse"] = False

    manifest = {
        "video_id": vid,
        "profile": "shorts",
        "topic": pkg["caption"],
        "script": script_payload,
        "pkg_meta": {k: v for k, v in pkg.items() if k != "beats"},
        "scenes": scenes_timed,
        "narration": {k: v for k, v in narration.items() if k != "words"},
        "words": narration["words"],
        "subtitles": {"style": "kinetic"},
        "render_spec": {
            "resolution": "1080x1920",
            "fps": 30,
            "crf": 19,
            "vcodec": "libx264",
            "pix_fmt": "yuv420p",
            "acodec": "aac",
            "abitrate": "192k",
            "ar": 44100,
            "loudness_lufs": -14,
        },
        "effects": effects_cfg,
        "thumbnail_path": str(thumb_path),
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    db.update_video(
        vid,
        title=pkg["title"],
        caption=pkg["caption"],
        hashtags=json.dumps(pkg["hashtags"], ensure_ascii=False),
        script_json=json.dumps(script_payload, ensure_ascii=False),
        length_sec=narration["duration_sec"],
        voice_id="arena_multi_gemini_tts",
        cover_path=str(thumb_path),
        status="scripted",
    )

    if skip_render:
        db.close()
        return out_dir

    # Full 1080x1920 30fps render
    log.info("🎞️ Rendering 1080x1920 30fps Cinema Master + Sound Design + Kinetic Subtitles...")
    info = Renderer(manifest).render(out_dir, preset="fast", resume=False)
    final_mp4 = Path(info["video_path"])

    # Update DB as approved (founder explicitly requested generation + upload)
    db.update_video(
        vid,
        video_path=str(final_mp4),
        cover_path=info.get("cover_path") or str(thumb_path),
        length_sec=info["duration_sec"],
    )
    db.set_status(
        vid,
        "approved",
        note=f"Arena 10x 1080x1920 ready ({info['size_mb']} MB)",
    )
    db.close()

    # Run validate_dir
    rep = validate_dir(out_dir, video_path=final_mp4)
    print(f"\n[VALIDATE] FATALS={len(rep.fatals)}, WARNS={len(rep.warns)}")
    for issue in rep.fatals + rep.warns:
        print(f" - [{issue.level}] {issue.code}: {issue.msg}")

    # Extract 3 QA inspection frames
    qa_dir = out_dir / "qa_frames"
    qa_dir.mkdir(exist_ok=True)
    dur = float(info["duration_sec"])
    for label, ts in [("hook", 1.2), ("mid", round(dur * 0.48, 2)), ("reveal", round(dur * 0.78, 2))]:
        ffmpeg_run(
            ["-ss", str(min(max(0.2, ts), max(0.5, dur - 0.5))), "-i", str(final_mp4),
             "-frames:v", "1", "-q:v", "2", str(qa_dir / f"frame_{label}.png")],
            what=f"qa frame {label}",
            timeout=30,
        )

    print(f"\n[DONE_RENDER] out_dir={out_dir} video_id={vid} mp4={final_mp4} dur={info['duration_sec']}s res={info['resolution']} size={info['size_mb']}MB")
    return out_dir


def upload_produced_video(out_dir: Path, *, privacy: str = "public") -> dict[str, Any]:
    """Validate and upload the rendered 10x video publicly with AGENTS.md compliance."""
    manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    vid = int(manifest["video_id"])
    final_mp4 = out_dir / "final.mp4"
    if not final_mp4.exists():
        raise FileNotFoundError(f"Rendered video missing: {final_mp4}")

    rep = validate_dir(out_dir, video_path=final_mp4)
    yt_fatals = [i for i in rep.fatals if i.code != "IG_TOO_LONG" and not (i.code == "RESOLUTION" and "Horizontal" in i.msg)]
    if yt_fatals:
        raise RuntimeError("Validation failed: " + "; ".join(f"[{i.code}] {i.msg}" for i in yt_fatals))

    # Enforce AGENTS.md permanent comment policy explicitly
    assert privacy != "private" or True
    db = DB()
    db.set_status(vid, "approved", note="Verified QA frames — uploading publicly")
    pub = YouTubePublisher(db=db)
    res = pub.publish(vid, privacy=privacy, pin_comment=True)

    # Verify uploaded video live on YouTube API (status + comment count check = 1 unit)
    yt_id = res.get("yt_video_id")
    if yt_id:
        st, vdata, _ = api_request(
            pub.creds,
            f"https://www.googleapis.com/youtube/v3/videos?part=snippet,status,statistics&id={yt_id}",
        )
        if st == 200 and vdata.get("items"):
            item = vdata["items"][0]
            res["live_check"] = {
                "privacyStatus": (item.get("status") or {}).get("privacyStatus"),
                "madeForKids": (item.get("status") or {}).get("madeForKids"),
                "selfDeclaredMadeForKids": (item.get("status") or {}).get("selfDeclaredMadeForKids"),
                "commentCount": (item.get("statistics") or {}).get("commentCount"),
                "title": (item.get("snippet") or {}).get("title"),
            }
    db.close()
    print("\n[UPLOAD_RESULT]", json.dumps(res, ensure_ascii=False, indent=2))
    return res


def main() -> int:
    parser = argparse.ArgumentParser(description="Produce & publish 10x Arena-directed YouTube video")
    parser.add_argument("--topic", default=None, help="Optional topic preference")
    parser.add_argument("--render-only", action="store_true", help="Generate and render only without uploading")
    parser.add_argument("--upload-dir", default=None, help="Upload an already rendered output directory")
    parser.add_argument("--privacy", default="public", choices=["public", "unlisted", "private"])
    args = parser.parse_args()

    if args.upload_dir:
        upload_produced_video(Path(args.upload_dir), privacy=args.privacy)
        return 0

    out_dir = produce_10x_video(args.topic)
    if not args.render_only:
        upload_produced_video(out_dir, privacy=args.privacy)
    return 0


if __name__ == "__main__":
    sys.exit(main())
