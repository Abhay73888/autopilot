"""
scripts/produce_solo_leveling_ch15_3d.py — Solo Leveling Chapter 15 Full 3D Blender Recap Producer.

Produces a widescreen (1920x1080 @ 24fps) Hindi multi-voice explanation of
Solo Leveling Chapter 15 ("Instant Dungeon: Hapjeong Station — Steel-Fanged Lycans,
Wolf Slayer Title, Level 15 Ceiling & Swamp Boss Blue Poison-Fang Kasaka"):

  1. Synthesizes multi-voice expressive Hindi narration (Narrator, Sung Jinwoo, System)
     with exact per-scene WAV durations + word-level timestamps (`captions_hi.srt`,
     `captions_en.srt`, and clean stylized ASS subtitles).
  2. Renders real 3D Blender 4.5.9 (EEVEE Next) animated scenes onto `D:\\AUTOPILOT_3D\\`
     using procedural 3D Hapjeong dungeon tunnels, descending mossy stairs, flooded
     swamp water, holographic System rings, animated 3D Jinwoo + Lycan + Kasaka Serpent
     silhouettes, and perspective-depth projected Chapter 15 manga panels.
  3. Mixes layered BGM (`assets/audio/suspense_bgm.mp3`) + procedural SFX from
     `pipeline.sound` + Broadcast Loudness Normalization (`-14.0 LUFS`, `TP=-1.5`).
  4. Renders a custom 3D hero thumbnail (`thumbnail.jpg` / `cover.jpg`), validates via
     `pipeline.validate.validate_dir(..., profile="recap")`, and optionally publishes
     directly to YouTube via `agents.publisher.YouTubePublisher` with Section 107 Fair Use,
     Creator Credits, Chapters, Captions, First Comment Bait, and Comments strictly ON.

All heavy files live on `D:\\AUTOPILOT_3D\\projects\\solo_leveling_ch15` to keep C: free.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import ssl
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

_REPO_ROOT = str(Path(__file__).resolve().parent.parent)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

import certifi
from PIL import Image, ImageDraw, ImageFont

from agents.publisher import YouTubePublisher
from agents.voice import _apply_speaker_audio_style, _call_gemini_tts, _pcm_to_wav
from core.config import CONFIG
from core.db import DB
from core.ffmpeg import ffmpeg_bin, probe
from pipeline.blender_3d_engine import (
    BlenderShotSpec,
    render_shots_batch,
    render_thumbnail_frame,
)
from pipeline.sound import build_sound_design_package
from pipeline.subtitles import build_ass, build_dual_srt
from pipeline.validate import validate_dir

ROOT = Path(CONFIG["_root"])
PROJECT_D_DIR = Path(r"D:\AUTOPILOT_3D\projects\solo_leveling_ch15")
SLICED_PANELS_DIR = PROJECT_D_DIR / "sliced_panels"
AUDIO_DIR = PROJECT_D_DIR / "audio"
BLENDER_WORK_DIR = PROJECT_D_DIR / "blender_work"
CLIPS_DIR = PROJECT_D_DIR / "clips_3d"
OUT_DIR = PROJECT_D_DIR / "output"


# Curated 18-scene breakdown strictly mapped to verified Chapter 15 sliced panels (cut_001..cut_078)
SCENES: list[dict[str, Any]] = [
    {
        "shot_id": "shot_01",
        "chapter": "Steel-Fanged Lycans Ambush",
        "panel": "cut_001.jpg",
        "speaker": "narrator",
        "emotion": "tense",
        "environment": "dungeon_wolves",
        "mood": "crimson_danger",
        "camera_motion": "orbit_left",
        "action_preset": "wolf_battle",
        "panel_layout": "split_action",
        "hud_title": "[STEEL-FANGED LYCAN]",
        "sfx": "braam_impact",
        "text_speak": "सोलो लेवलिंग चैप्टर पंद्रह की शुरुआत ही मौत के साये से होती है! हापजोंग इंस्टेंट डंजन में खूंखार लाल भेड़ियों ने सुंग जिन-वू को चारों तरफ से घेर लिया है!",
        "text_sub": "Hapjeong Dungeon mein khoonkhar Steel-Fanged Lycans ne Jinwoo ko gher liya!",
        "en_sub": "Solo Leveling Chapter 15 opens in chaos as Steel-Fanged Lycans corner Sung Jinwoo.",
    },
    {
        "shot_id": "shot_02",
        "panel": "cut_004.jpg",
        "speaker": "jinwoo",
        "emotion": "shocked",
        "environment": "dungeon_wolves",
        "mood": "crimson_danger",
        "camera_motion": "impact_shake",
        "action_preset": "jinwoo_slash",
        "panel_layout": "floating_cinema",
        "hud_title": "[BLADE DAMAGED!]",
        "sfx": "c_rank_blade_slash",
        "text_speak": "अरे यार... मेरी तलवार की धार तो पूरी तरह टूटने वाली है! अगर अभी ये हथियार जवाब दे गया, तो जिंदा बाहर निकलना नामुमकिन होगा!",
        "text_sub": "Jinwoo ki talwar tootne wali hai — bina hathiyar kaise bachega?!",
        "en_sub": "Jinwoo notices his steel blade has chipped mid-fight right as monsters rush in!",
    },
    {
        "shot_id": "shot_03",
        "panel": "cut_006.jpg",
        "speaker": "narrator",
        "emotion": "tense",
        "environment": "panel_sanctuary",
        "mood": "amber_flashback",
        "camera_motion": "dolly_in",
        "action_preset": "monolith_lore",
        "panel_layout": "floating_cinema",
        "hud_title": "[FLASHBACK: E-RANK DAYS]",
        "sfx": "heartbeat_low",
        "text_speak": "यहाँ हमें एक फ्लैशबैक दिखता है! ई-रैंक होने के कारण जिन-वू कभी अच्छा हथियार नहीं खरीद पाया था — उसका एकमात्र खंजर भी पिछले बॉस फाइट में टूट गया!",
        "text_sub": "Flashback: E-Rank hone ki wajah se Jinwoo ka purana dagger bhi toot gaya tha!",
        "en_sub": "Flashback reveals why Jinwoo only carries cheap gear after breaking his dagger earlier.",
    },
    {
        "shot_id": "shot_04",
        "panel": "cut_011.jpg",
        "speaker": "narrator",
        "emotion": "epic",
        "environment": "dungeon_wolves",
        "mood": "crimson_danger",
        "camera_motion": "hero_sweep",
        "action_preset": "jinwoo_slash",
        "panel_layout": "split_action",
        "hud_title": "[CRITICAL STRIKE!]",
        "sfx": "braam_impact",
        "text_speak": "लेकिन आज का जिन-वू कमजोर नहीं है! टूटी तलवार की धार से ही वो बिजली की रफ्तार से पलटवार करता है और भेड़िये का जबड़ा चीर देता है!",
        "text_sub": "Tooti talwar se bhi Jinwoo ne Steel-Fanged Lycan ka jabda cheer diya!",
        "en_sub": "Even with a shattered blade, Jinwoo unleashes brutal lethal strikes on the pack.",
    },
    {
        "shot_id": "shot_05",
        "chapter": "Wolf Slayer Title & System Dilemma",
        "panel": "cut_014.jpg",
        "speaker": "system",
        "emotion": "serious",
        "environment": "system_hologram",
        "mood": "emerald_title",
        "camera_motion": "orbit_right",
        "action_preset": "system_hud",
        "panel_layout": "floating_cinema",
        "hud_title": "[TITLE: WOLF SLAYER]",
        "sfx": "notif_ding",
        "text_speak": "System Notification! Title Acquired: Wolf Slayer! Forty percent increased experience gained against all beast-type monsters!",
        "text_sub": "[TITLE: WOLF SLAYER] Beast monsters par +40% XP aur damage boost!",
        "en_sub": "System grants the Wolf Slayer title: +40% XP boost against beast-type monsters.",
    },
    {
        "shot_id": "shot_06",
        "panel": "cut_016.jpg",
        "speaker": "narrator",
        "emotion": "tense",
        "environment": "system_hologram",
        "mood": "cyan_system",
        "camera_motion": "orbit_left",
        "action_preset": "system_hud",
        "panel_layout": "floating_cinema",
        "hud_title": "[SYSTEM INVENTORY]",
        "sfx": "notif_ding",
        "text_speak": "सिस्टम इन्वेंटरी में चौंतीस वुल्फ फैंग्स, दो पुराने खंजर और एक टेलीपोर्ट हर्थस्टोन है! बाहर निकलने का रास्ता खुला है... पर जिन-वू रुक जाता है!",
        "text_sub": "Inventory mein 34 Wolf Fangs aur Hearthstone hai — par kya wo bhaagega?",
        "en_sub": "Inventory holds 34 Wolf Fangs, worn daggers, and an escape Hearthstone.",
    },
    {
        "shot_id": "shot_07",
        "panel": "cut_018.jpg",
        "speaker": "jinwoo",
        "emotion": "angry",
        "environment": "system_hologram",
        "mood": "cyan_system",
        "camera_motion": "dolly_in",
        "action_preset": "monolith_lore",
        "panel_layout": "floating_cinema",
        "hud_title": "[ADVANCE OR RETREAT?]",
        "sfx": "whoosh_energy",
        "text_speak": "नहीं! इतनी आसानी से ताकतवर बनने का दूसरा मौका जिंदगी में फिर कभी नहीं मिलेगा! चाहे कुछ भी हो जाए, आज मैं पीछे नहीं हटूंगा!",
        "text_sub": "Jinwoo ka faisla: Itni aasani se strong banne ka mauka nahi chhodunga!",
        "en_sub": "Jinwoo refuses to flee—there is no guarantee of getting this strong so easily again.",
    },
    {
        "shot_id": "shot_08",
        "panel": "cut_022.jpg",
        "speaker": "narrator",
        "emotion": "serious",
        "environment": "panel_sanctuary",
        "mood": "abyss_blue",
        "camera_motion": "dolly_in",
        "action_preset": "monolith_lore",
        "panel_layout": "panel_scroll",
        "hud_title": "[BUDDHA'S PALM]",
        "sfx": "heartbeat_low",
        "text_speak": "जिन-वू सोचता है कि शायद वो भी किसी अनजान शक्ति के इशारों पर वूकोंग की तरह नाच रहा है — फिर भी डर को कुचलकर वो गहरे अंधेरे में कदम रखता है!",
        "text_sub": "Wukong ki tarah anjaan shakti ke jaal mein phans kar bhi wo aage badhta hai!",
        "en_sub": "Like Wukong in Buddha's palm, Jinwoo embraces the System's mystery and steps deeper.",
    },
    {
        "shot_id": "shot_09",
        "chapter": "Pattern Mastery & Steel Fang Raikan",
        "panel": "cut_028.jpg",
        "speaker": "narrator",
        "emotion": "epic",
        "environment": "dungeon_wolves",
        "mood": "crimson_danger",
        "camera_motion": "hero_sweep",
        "action_preset": "wolf_battle",
        "panel_layout": "split_action",
        "hud_title": "[BRIGA & RAZAN]",
        "sfx": "c_rank_blade_slash",
        "text_speak": "आगे बढ़ते ही रेज़र क्लॉ ब्रिगा और ब्लैक शैडो राज़न जैसे खूंखार दानव हमला कर देते हैं — मगर अब जिन-वू की आंखें हर हरकत को पढ़ने लगी हैं!",
        "text_sub": "Razor Claw Briga aur Shadow Razan ka attack — Jinwoo ab speed se tez hai!",
        "en_sub": "Razor Claw Briga and Black Shadow Razan swarm him, yet Jinwoo outpaces them all.",
    },
    {
        "shot_id": "shot_10",
        "panel": "cut_036.jpg",
        "speaker": "jinwoo",
        "emotion": "epic",
        "environment": "dungeon_wolves",
        "mood": "cyan_system",
        "camera_motion": "impact_shake",
        "action_preset": "jinwoo_slash",
        "panel_layout": "floating_cinema",
        "hud_title": "[ATTACK PATTERNS]",
        "sfx": "c_rank_blade_slash",
        "text_speak": "बिल्कुल एक गेम की तरह... एक बार इनके अटैक पैटर्न समझ में आ जाएं, तो इनसे बचना बच्चों का खेल हो जाता है!",
        "text_sub": "'Ek baar pattern samajh aa jaye, toh inse bachna asaan hai!'",
        "en_sub": "'Once I read their attack patterns, dodging feels just like mastering a game!'",
    },
    {
        "shot_id": "shot_11",
        "panel": "cut_040.jpg",
        "speaker": "narrator",
        "emotion": "epic",
        "environment": "dungeon_wolves",
        "mood": "cyan_system",
        "camera_motion": "hero_sweep",
        "action_preset": "jinwoo_slash",
        "panel_layout": "floating_cinema",
        "hud_title": "[STEEL FANG RAIKAN]",
        "sfx": "braam_impact",
        "text_speak": "नीली चमकती आंखों के साथ जिन-वू हवा में छलांग लगाता है, और एक ही जोरदार वार में खूंखार लाल स्टील फैंग राइकन के दो टुकड़े कर देता है!",
        "text_sub": "Neeli roshni ke saath ek hi vaar mein Red Raikan dher ho gaya!",
        "en_sub": "With blazing cyan eyes, Jinwoo leaps and splits the crimson Steel Fang Raikan cleanly!",
    },
    {
        "shot_id": "shot_12",
        "chapter": "Color Secret & Level 15 Ceiling",
        "panel": "cut_046.jpg",
        "speaker": "narrator",
        "emotion": "serious",
        "environment": "system_hologram",
        "mood": "cyan_system",
        "camera_motion": "orbit_left",
        "action_preset": "system_hud",
        "panel_layout": "floating_cinema",
        "hud_title": "[NAME COLOR TIERS]",
        "sfx": "notif_ding",
        "text_speak": "यहाँ सिस्टम का एक बहुत बड़ा राज़ खुलता है! मॉन्स्टर का सफेद नाम मतलब कमजोर, नारंगी नाम मतलब ताकतवर राइकन, और लाल नाम मतलब जानलेवा खतरा!",
        "text_sub": "White = Weak (Goblin), Orange = Strong (Raikan), Red = Deadly Boss!",
        "en_sub": "Jinwoo cracks the color code: White is weak, Orange is strong, Red is lethal.",
    },
    {
        "shot_id": "shot_13",
        "panel": "cut_053.jpg",
        "speaker": "jinwoo",
        "emotion": "tense",
        "environment": "system_hologram",
        "mood": "cyan_system",
        "camera_motion": "orbit_right",
        "action_preset": "system_hud",
        "panel_layout": "floating_cinema",
        "hud_title": "[STATUS: LEVEL 15]",
        "sfx": "notif_ding",
        "text_speak": "अजीब बात है... राइकन का नाम अब सफेद दिख रहा है, और मेरा स्टेटस लेवल पंद्रह पर आकर रुक सा गया है! मगर नीचे से इतने रोंगटे खड़े करने वाला डर क्यों आ रहा है?",
        "text_sub": "[STATUS: LVL 15 | HP 1105] XP ruk gaya — par neeche kuch bhayanak chhupa hai!",
        "en_sub": "At Level 15 (HP 1105), weak beasts give no XP—yet dread radiates from below.",
    },
    {
        "shot_id": "shot_14",
        "chapter": "Descending into Hapjeong's Flooded Abyss",
        "panel": "cut_058.jpg",
        "speaker": "narrator",
        "emotion": "tense",
        "environment": "subway_stairs",
        "mood": "abyss_blue",
        "camera_motion": "stairs_descend",
        "action_preset": "stairs_walk",
        "panel_layout": "split_action",
        "hud_title": "[ENDLESS STAIRS]",
        "sfx": "heartbeat_low",
        "text_speak": "हरी काई और ठंडे कोहरे से ढकी ये अंधेरी सीढ़ियाँ खत्म ही नहीं हो रही हैं! हर कदम पर सन्नाटा गहरा होता जा रहा है — क्या ये सच में हापजोंग स्टेशन है?",
        "text_sub": "Andheri kai wali seedhiyan neeche jaati rehti hain — kya ye sach mein subway hai?",
        "en_sub": "Descending endless moss-choked stairs in eerie silence, the subway bends reality.",
    },
    {
        "shot_id": "shot_15",
        "panel": "cut_062.jpg",
        "speaker": "narrator",
        "emotion": "serious",
        "environment": "subway_stairs",
        "mood": "abyss_blue",
        "camera_motion": "stairs_descend",
        "action_preset": "stairs_walk",
        "panel_layout": "panel_scroll",
        "hud_title": "[FLOODED CAVERN]",
        "sfx": "whoosh_energy",
        "text_speak": "सबसे निचले तल पर पूरा सबवे स्टेशन जहरीले नीले दलदल में बदल चुका है! और ठीक उसी अंधेरे से एक दैत्याकार साया अचानक प्रकट होता है!",
        "text_sub": "Neeche poora station jaharile neele daldal mein dooba hai — saya ubhra!",
        "en_sub": "The deepest floor has morphed into a glowing flooded swamp—and something stirs.",
    },
    {
        "shot_id": "shot_16",
        "chapter": "Swamp Boss: Blue Venom-Fanged Kasaka",
        "panel": "cut_066.jpg",
        "speaker": "narrator",
        "emotion": "epic",
        "environment": "swamp_boss",
        "mood": "crimson_danger",
        "camera_motion": "impact_shake",
        "action_preset": "kasaka_boss",
        "panel_layout": "floating_cinema",
        "hud_title": "[LIGHTNING AMBUSH!]",
        "sfx": "braam_impact",
        "text_speak": "पलक झपकते ही बिजली जैसी रफ्तार से एक हमला होता है! जिन-वू सीधे कंक्रीट की दीवार से जा टकराता है और खून की उल्टी करने लगता है!",
        "text_sub": "FAST!! Bijli jaisi raftar se hamla — Jinwoo deewar mein ja ghusa!",
        "en_sub": "In a blink, a blinding strike slams Jinwoo straight into the concrete wall!",
    },
    {
        "shot_id": "shot_17",
        "panel": "cut_070.jpg",
        "speaker": "jinwoo",
        "emotion": "shocked",
        "environment": "swamp_boss",
        "mood": "crimson_danger",
        "camera_motion": "impact_shake",
        "action_preset": "monolith_lore",
        "panel_layout": "split_action",
        "hud_title": "[SWORD SHATTERED!]",
        "sfx": "c_rank_blade_slash",
        "text_speak": "क्या?! मेरी तलवार... एक ही वार में टुकड़े-टुकड़े होकर बिखर गई?! इतने लेवल बढ़ाने के बावजूद मैं इसका हमला देख तक नहीं पाया!",
        "text_sub": "'Meri talwar ek hi jhatke mein toot gayi?! Ye kaun si bala hai?!'",
        "en_sub": "Jinwoo stares in shock as his steel blade shatters into pieces before the unseen foe.",
    },
    {
        "shot_id": "shot_18",
        "panel": "cut_074.jpg",
        "speaker": "narrator",
        "emotion": "epic",
        "environment": "swamp_boss",
        "mood": "violet_boss",
        "camera_motion": "low_angle_tower",
        "action_preset": "kasaka_boss",
        "panel_layout": "split_action",
        "hud_title": "[BOSS: KASAKA (ORANGE)]",
        "sfx": "braam_impact",
        "text_speak": "दलाल से ऊपर उठता है स्वैम्प का बादशाह — ब्लू पॉइज़न फैंग कसाका! और इसका नाम अभी भी नारंगी है! टूटी तलवार घुमाते हुए जिन-वू गरजता है — अगले चैप्टर के लिए सब्सक्राइब करें!",
        "text_sub": "Swamp Boss Blue Poison Fang Kasaka! Name abhi bhi ORANGE hai! Subscribe for Ch 16!",
        "en_sub": "Swamp's Ruler Blue Poison Fang Kasaka rises—still Orange! Jinwoo grips his broken hilt!",
    },
]


def _install_proxy_ssl_ca() -> None:
    """Ensure aiohttp/edge-tts trusts the environment proxy CA bundle without disabling TLS."""
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    if not ca or not os.path.exists(ca):
        return
    orig_create = ssl.create_default_context

    def _patched_ctx(*args, **kwargs):
        ctx = orig_create(*args, **kwargs)
        try:
            ctx.load_verify_locations(cafile=ca)
        except Exception:
            pass
        try:
            ctx.load_verify_locations(cafile=certifi.where())
        except Exception:
            pass
        return ctx

    ssl.create_default_context = _patched_ctx


def _audio_duration(path: Path) -> float:
    info = probe(path)
    for st in info.get("streams", []):
        if st.get("codec_type") == "audio" and st.get("duration"):
            return float(st["duration"])
    return float(info.get("format", {}).get("duration", 0.0) or 0.0)


async def _edge_tts_to_wav(text: str, speaker: str, emotion: str, out_wav: Path) -> None:
    import edge_tts

    voice = "hi-IN-MadhurNeural"
    rate = "+11%"
    pitch = "-3Hz"
    if speaker == "jinwoo":
        voice = "hi-IN-MadhurNeural"
        rate = "+15%"
        pitch = "+4Hz"
    elif speaker == "system":
        voice = "en-US-JennyNeural"
        rate = "+8%"
        pitch = "+2Hz"

    raw_mp3 = out_wav.with_suffix(".raw.mp3")
    for attempt in range(1, 5):
        try:
            comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            await comm.save(str(raw_mp3))
            if raw_mp3.exists() and raw_mp3.stat().st_size > 400:
                break
        except Exception as exc:
            if attempt == 4:
                raise RuntimeError(f"Edge-TTS failed for {speaker}: {exc}") from exc
            await asyncio.sleep(1.5 * attempt)

    _apply_speaker_audio_style(raw_mp3, speaker, emotion, "main")
    ff = ffmpeg_bin()
    dsp = (
        "highpass=f=75,"
        "equalizer=f=130:t=q:w=1.5:g=3.0,"
        "equalizer=f=420:t=q:w=2.0:g=-1.6,"
        "equalizer=f=2800:t=q:w=1.8:g=2.4,"
        "acompressor=threshold=-15dB:ratio=3.2:attack=15:release=110:makeup=2.0dB"
    )
    subprocess.run(
        [
            ff, "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_mp3),
            "-af", dsp,
            "-c:a", "pcm_s16le", "-ar", "44100", "-ac", "2",
            str(out_wav),
        ],
        check=True,
    )
    raw_mp3.unlink(missing_ok=True)


def synthesize_all_dialogue(*, prefer_gemini: bool = True) -> dict[str, Any]:
    """Generate per-scene WAV files + master concatenated narration WAV and exact timestamps."""
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    _install_proxy_ssl_ca()

    voice_map = {
        "narrator": "Charon",
        "jinwoo": "Puck",
        "system": "Kore",
    }

    timings: list[dict[str, Any]] = []
    words: list[dict[str, Any]] = []
    engines_used: set[str] = set()
    wav_paths: list[Path] = []
    cur_t = 0.0
    gemini_disabled = not prefer_gemini

    for idx, sc in enumerate(SCENES):
        sid = sc["shot_id"]
        wav_path = AUDIO_DIR / f"{sid}.wav"
        speaker = sc["speaker"]
        emotion = sc["emotion"]
        text_speak = sc["text_speak"]
        engine_used = "cached"

        if not (wav_path.exists() and wav_path.stat().st_size > 10_000):
            used_gem = False
            if not gemini_disabled:
                # Only try Gemini 3.1 on hero/dialogue accents while keeping pacing crisp; fallback gracefully
                try:
                    raw_gem_wav = AUDIO_DIR / f"{sid}_gem.wav"
                    pcm = _call_gemini_tts(
                        text_speak,
                        voice_name=voice_map.get(speaker, "Charon"),
                        model="gemini-3.1-flash-tts-preview",
                    )
                    _pcm_to_wav(pcm, raw_gem_wav, sample_rate=24000)
                    ff = ffmpeg_bin()
                    subprocess.run(
                        [
                            ff, "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
                            "-i", str(raw_gem_wav),
                            "-c:a", "pcm_s16le", "-ar", "44100", "-ac", "2",
                            str(wav_path),
                        ],
                        check=True,
                    )
                    raw_gem_wav.unlink(missing_ok=True)
                    engine_used = "gemini-3.1-flash-tts-preview"
                    used_gem = True
                    time.sleep(2.2)
                except Exception as exc:
                    print(f"  [TTS] {sid} Gemini fallback to Edge-TTS ({str(exc)[:80]})", flush=True)
                    if "429" in str(exc) or "quota" in str(exc).lower():
                        gemini_disabled = True

            if not used_gem:
                asyncio.run(_edge_tts_to_wav(text_speak, speaker, emotion, wav_path))
                engine_used = f"edge-tts ({speaker})"
        else:
            engine_used = "edge-tts (cached)"

        engines_used.add(engine_used)
        dur = round(max(3.5, _audio_duration(wav_path)), 3)
        start = round(cur_t, 3)
        end = round(cur_t + dur, 3)
        cur_t = end
        wav_paths.append(wav_path)

        timings.append({
            "idx": idx,
            "shot_id": sid,
            "speaker": speaker,
            "start": start,
            "end": end,
            "dur": dur,
            "engine": engine_used,
            "chapter": sc.get("chapter"),
            "text_sub": sc["text_sub"],
            "en_sub": sc["en_sub"],
            "sfx": sc.get("sfx"),
        })

        # Distribute word timestamps cleanly across scene window for ASS / SRT generators
        sub_tokens = [w for w in sc["text_sub"].split() if w.strip()]
        n_tok = max(1, len(sub_tokens))
        pad_start = start + 0.12
        usable = max(0.5, dur - 0.28)
        step = usable / n_tok
        for wi, wtxt in enumerate(sub_tokens):
            words.append({
                "w": wtxt,
                "word": wtxt,
                "start": round(pad_start + wi * step, 3),
                "end": round(pad_start + (wi + 1) * step, 3),
                "speaker": speaker,
            })

        print(f"  [TTS] {sid}: {dur:.2f}s [{speaker}] via {engine_used}", flush=True)

    # Concatenate all WAVs into master narration track
    concat_txt = AUDIO_DIR / "concat.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in wav_paths),
        encoding="utf-8",
    )
    narration_wav = AUDIO_DIR / "narration_master.wav"
    ff = ffmpeg_bin()
    subprocess.run(
        [
            ff, "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c:a", "pcm_s16le", "-ar", "44100", "-ac", "2",
            str(narration_wav),
        ],
        check=True,
    )

    meta = {
        "total_sec": round(cur_t, 3),
        "timings": timings,
        "words": words,
        "engines_used": sorted(engines_used),
        "narration_wav": str(narration_wav),
    }
    (AUDIO_DIR / "timings.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return meta


def render_3d_scenes(timings: list[dict[str, Any]], *, width: int = 1920, height: int = 1080, samples: int = 4) -> list[Path]:
    """Render all Blender 3D diorama scenes synced exactly to audio timings."""
    shots: list[BlenderShotSpec] = []
    for sc, tm in zip(SCENES, timings):
        panel_file = SLICED_PANELS_DIR / sc["panel"]
        if not panel_file.exists():
            raise FileNotFoundError(f"Missing sliced panel: {panel_file}")
        shots.append(
            BlenderShotSpec(
                shot_id=sc["shot_id"],
                duration_sec=float(tm["dur"]),
                environment=sc["environment"],
                mood=sc["mood"],
                camera_motion=sc["camera_motion"],
                action_preset=sc["action_preset"],
                panel_path=str(panel_file),
                panel_layout=sc["panel_layout"],
                hud_title=sc["hud_title"],
                fps=24,
                width=width,
                height=height,
                samples=samples,
            )
        )

    print(f"[3D] Launching headless Blender 4.5.9 batch for {len(shots)} shots ({width}x{height}, samples={samples})...", flush=True)
    clips = render_shots_batch(
        shots,
        work_dir=BLENDER_WORK_DIR,
        out_videos_dir=CLIPS_DIR,
        keep_frames=False,
        render_format="JPEG",
    )
    print(f"[3D] All {len(clips)} 3D clips ready on D: -> {CLIPS_DIR}", flush=True)
    return clips


def composite_final_episode(audio_meta: dict[str, Any], clips: list[Path], *, width: int = 1920, height: int = 1080) -> dict[str, Any]:
    """Concat 3D scene clips, mix BGM + pipeline SFX + sidechain ducking, burn stylized ASS subs, and emit SRTs + 3D Thumbnail."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    timings = audio_meta["timings"]
    total = float(audio_meta["total_sec"])
    ff = ffmpeg_bin()

    # 1. Concat all 3D video tracks cleanly to continuous silent master video
    vid_list = OUT_DIR / "vid_concat.txt"
    vid_list.write_text(
        "\n".join(f"file '{c.as_posix()}'" for c in clips),
        encoding="utf-8",
    )
    silent_video = OUT_DIR / "video_3d_concat.mp4"
    subprocess.run(
        [
            ff, "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(vid_list),
            "-c:v", "libx264", "-preset", "medium", "-crf", "19",
            "-r", "24", "-pix_fmt", "yuv420p", "-an",
            "-t", f"{total:.3f}",
            str(silent_video),
        ],
        check=True,
    )

    # 2. Mix Voice + Suspense BGM + Sound Design SFX + Broadcast -14 LUFS Normalization
    bgm_path = ROOT / "assets" / "audio" / "suspense_bgm.mp3"
    cuts = [float(t["start"]) for t in timings[1:]]
    reveal_sec = next((float(t["start"]) for t in timings if t["shot_id"] == "shot_18"), total * 0.85)
    notif_sec = next((float(t["start"]) for t in timings if t["shot_id"] == "shot_05"), total * 0.25)

    snd = build_sound_design_package(total, cuts, reveal_sec=reveal_sec, notif_sec=notif_sec)
    n_snd_inputs = snd["inputs"].count("-i")

    inputs = ["-i", audio_meta["narration_wav"]] + snd["inputs"]
    parts = list(snd["parts"])

    if bgm_path.exists():
        bgm_idx = 1 + n_snd_inputs
        inputs += ["-stream_loop", "-1", "-t", f"{total:.2f}", "-i", str(bgm_path)]
        parts.append(
            f"[{bgm_idx}:a]highpass=f=45,lowpass=f=12000,volume=0.22,"
            f"afade=t=in:st=0:d=1.5,afade=t=out:st={max(0.2, total-2.2):.2f}:d=2.2,"
            f"aformat=channel_layouts=stereo[bgm_mus]"
        )
        parts.append(f"{snd['bg_label']}[bgm_mus]amix=inputs=2:duration=shortest:normalize=0[bg_all]")
        bg_final_lbl = "[bg_all]"
    else:
        bg_final_lbl = snd["bg_label"]

    parts.append(
        f"[0:a]volume=1.18,aformat=channel_layouts=stereo[narr_a];"
        f"{bg_final_lbl}[narr_a]sidechaincompress=threshold=0.025:ratio=4.5:attack=15:release=300[bg_ducked];"
        f"[narr_a][bg_ducked]amix=inputs=2:duration=first:normalize=0[mix_raw];"
        f"[mix_raw]loudnorm=I=-14.0:TP=-1.5:LRA=11,aresample=48000[aout]"
    )

    master_m4a = OUT_DIR / "audio_master.m4a"
    subprocess.run(
        [
            ff, "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
            *inputs,
            "-filter_complex", ";".join(parts),
            "-map", "[aout]",
            "-t", f"{total:.3f}",
            "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
            str(master_m4a),
        ],
        check=True,
    )

    # 3. Build Subtitles (ASS burn-in + Dual EN/HI SRT files)
    ass_path = OUT_DIR / "subs.ass"
    norm_words = [
        {"w": w.get("w") or w.get("word", ""), "word": w.get("word") or w.get("w", ""), "start": w["start"], "end": w["end"]}
        for w in audio_meta["words"]
    ]
    build_ass(
        words=norm_words,
        hook_text="",
        out_path=ass_path,
        width=width,
        height=height,
        words_per_group=6,
        style="clean",
    )

    hi_srt_lines = []
    en_srt_lines = []

    def _srt_ts(s: float) -> str:
        ms = int(round((s - int(s)) * 1000))
        sec = int(s) % 60
        mn = (int(s) // 60) % 60
        hr = int(s) // 3600
        return f"{hr:02d}:{mn:02d}:{sec:02d},{ms:03d}"

    for i, tm in enumerate(timings, 1):
        t0, t1 = _srt_ts(tm["start"]), _srt_ts(tm["end"])
        hi_srt_lines.append(f"{i}\n{t0} --> {t1}\n{tm['text_sub']}\n")
        en_srt_lines.append(f"{i}\n{t0} --> {t1}\n{tm['en_sub']}\n")

    (OUT_DIR / "captions_hi.srt").write_text("\n".join(hi_srt_lines), encoding="utf-8")
    (OUT_DIR / "captions_en.srt").write_text("\n".join(en_srt_lines), encoding="utf-8")

    # 4. Final Mux + Clean Widescreen Bottom Subtitles
    final_mp4 = OUT_DIR / "final.mp4"
    fonts_dir = (ROOT / "assets" / "fonts").as_posix().replace(":", r"\:")
    ass_esc = ass_path.as_posix().replace(":", r"\:")
    vf = f"ass='{ass_esc}':fontsdir='{fonts_dir}'"

    subprocess.run(
        [
            ff, "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-i", str(silent_video),
            "-i", str(master_m4a),
            "-vf", vf,
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19",
            "-pix_fmt", "yuv420p", "-c:a", "copy",
            "-movflags", "+faststart",
            "-t", f"{total:.3f}",
            str(final_mp4),
        ],
        check=True,
    )

    # 5. Render 3D Hero Keyframe Thumbnail + High-Contrast Typography
    raw_thumb = OUT_DIR / "thumb_raw_3d.png"
    render_thumbnail_frame(
        raw_thumb,
        panel_path=SLICED_PANELS_DIR / "cut_075.jpg",
        hud_title="",
        work_dir=BLENDER_WORK_DIR / "thumb_work",
    )
    thumb_jpg = OUT_DIR / "thumbnail.jpg"
    cover_jpg = OUT_DIR / "cover.jpg"
    _decorate_thumbnail(raw_thumb, thumb_jpg)
    cover_jpg.write_bytes(thumb_jpg.read_bytes())

    # 6. Chapters & Manifest for Validator / Publisher
    chapters = [
        {"title": tm["chapter"], "start_sec": tm["start"]}
        for tm in timings
        if tm.get("chapter")
    ]
    script_payload = {
        "profile": "recap",
        "title": "Solo Leveling Chapter 15 Explained in 3D | Jinwoo vs Boss Kasaka (Hindi)",
        "caption": (
            "Solo Leveling Chapter 15 ka poora 3D animation breakdown Hindi mein! "
            "Hapjeong Station Dungeon ke andar Steel-Fanged Lycans se ladd kar Sung Jinwoo "
            "paata hai [WOLF SLAYER] Title aur Level 15 tak pahunchta hai — par neeche flooded "
            "swamp mein uska samna hota hai Boss Blue Poison-Fang Kasaka se!"
        ),
        "attribution": "Original Webtoon by Chugong, Art by DUBU (REDICE Studio), D&C Media. Transformative 3D Blender & Hindi commentary by AUTOPILOT Studio.",
        "comment_bait": "Aapko kya lagta hai — Bina talwar ke Jinwoo Level 15 par Boss Kasaka ko kaise harayega? Comment mein apni theory likho!",
        "chapters": chapters,
        "hashtags": ["SoloLeveling", "SoloLevelingHindi", "Blender3D", "SungJinwoo", "AnimeExplained"],
        "tags": [
            "Solo Leveling Chapter 15",
            "Solo Leveling Chapter 15 Explained Hindi",
            "Solo Leveling 3D Animation",
            "Sung Jinwoo vs Kasaka",
            "Blue Poison Fang Kasaka",
            "Wolf Slayer Title",
            "Solo Leveling Manga Recap Hindi",
            "Blender 3D Anime",
            "Manhwa Explained in Hindi",
            "Solo Leveling Episode Breakdown",
        ],
    }

    manifest = {
        "profile": "recap",
        "script": script_payload,
        "words": audio_meta["words"],
        "scenes": [
            {"shot_id": sc["shot_id"], "provider": "blender_3d_eevee_next", "environment": sc["environment"], "panel": sc["panel"]}
            for sc in SCENES
        ],
        "narration": {
            "engines_used": audio_meta["engines_used"],
            "lines": timings,
        },
        "render": {
            "resolution": f"{width}x{height}",
            "fps": 24,
            "duration_sec": total,
            "ffmpeg_version": "system",
            "video_path": str(final_mp4),
        },
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # Clean intermediate large temp concat files
    silent_video.unlink(missing_ok=True)
    return {
        "final_mp4": final_mp4,
        "thumbnail": thumb_jpg,
        "manifest": manifest,
        "total_sec": total,
    }


def _decorate_thumbnail(raw_png: Path, out_jpg: Path) -> None:
    """Composite crisp dark rim vignette & bold readable headline over the 3D Blender keyframe."""
    with Image.open(raw_png) as im:
        img = im.convert("RGBA")

    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    # Dark cinematic gradient banner along bottom-left for 100% readable typography
    for y in range(int(h * 0.62), h):
        ratio = max(0.0, (y - h * 0.62) / (h * 0.38))
        alpha = int(215 * (ratio ** 0.85))
        draw.line([(0, y), (w, y)], fill=(6, 10, 22, alpha))

    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)

    font_candidates = [
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        str(ROOT / "assets" / "fonts" / "NotoSansDevanagari-Bold.ttf"),
    ]
    font_big = font_sub = None
    for fc in font_candidates:
        if os.path.exists(fc):
            font_big = ImageFont.truetype(fc, 68)
            font_sub = ImageFont.truetype(fc, 40)
            break
    if font_big is None:
        font_big = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    # Main Hook + Badge in Bottom Left Safe Area
    draw.rectangle([(36, h - 220), (370, h - 168)], fill=(18, 175, 255, 240))
    draw.text((52, h - 216), "3D EXPLAINED CH.15", font=font_sub, fill=(5, 10, 20, 255))

    def _stroke_text(pos, txt, font, fill_col, stroke_col=(0, 0, 0, 255)):
        x, y = pos
        for dx in (-3, 0, 3):
            for dy in (-3, 0, 3):
                if dx or dy:
                    draw.text((x + dx, y + dy), txt, font=font, fill=stroke_col)
        draw.text((x, y), txt, font=font, fill=fill_col)

    _stroke_text((36, h - 158), "LVL 15 JINWOO vs", font=font_big, fill_col=(255, 255, 255, 255))
    _stroke_text((36, h - 86), "BOSS KASAKA!", font=font_big, fill_col=(255, 165, 35, 255))

    img.convert("RGB").save(out_jpg, "JPEG", quality=94, optimize=True)


def publish_to_youtube(res: dict[str, Any], *, privacy: str = "public") -> dict[str, Any]:
    """Validate final output directory, register DB entry, and upload publicly via YouTubePublisher."""
    final_mp4: Path = res["final_mp4"]
    rep = validate_dir(final_mp4.parent, deep=True, profile="recap", video_path=final_mp4)
    rep.print()
    if not rep.ok:
        fatals = "; ".join(f"[{i.code}] {i.msg}" for i in rep.fatals)
        raise RuntimeError(f"Validation failed before upload: {fatals}")

    mf = res["manifest"]
    sc = mf["script"]

    db = DB()
    try:
        vid = db.create_video(
            topic="Solo Leveling Chapter 15 3D Explanation",
            title=sc["title"],
            caption=sc["caption"],
            hashtags=sc["hashtags"],
            hook_type="blender_3d_recap",
            script_json=json.dumps(sc, ensure_ascii=False),
            length_sec=int(round(res["total_sec"])),
            status="planned",
            series_name="Solo Leveling 3D Explained (Hindi)",
        )
        db.update_video(
            vid,
            video_path=str(final_mp4),
            cover_path=str(res["thumbnail"]),
            length_sec=int(round(res["total_sec"])),
        )
        db.set_status(vid, "approved", note="Blender 3D recap verified & approved")

        pub = YouTubePublisher(db=db)
        pub_res = pub.publish(vid, privacy=privacy, pin_comment=True)
        return {"video_db_id": vid, "validation": rep.facts, **pub_res}
    finally:
        db.close()


def main():
    ap = argparse.ArgumentParser(description="Solo Leveling Ch15 Full 3D Blender Producer")
    ap.add_argument("--stage", choices=["tts", "render_3d", "composite", "publish", "all"], default="all")
    ap.add_argument("--privacy", choices=["public", "unlisted", "private"], default="public")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--samples", type=int, default=4)
    ap.add_argument("--no-gemini-tts", action="store_true", help="Skip Gemini TTS and use Edge-TTS directly")
    args = ap.parse_args()

    timings_path = AUDIO_DIR / "timings.json"
    if args.stage in ("tts", "all") or not timings_path.exists():
        print("=== STAGE 1: MULTI-VOICE AUDIO & TIMINGS ===", flush=True)
        audio_meta = synthesize_all_dialogue(prefer_gemini=not args.no_gemini_tts)
        print(f"Master audio duration: {audio_meta['total_sec']:.2f}s across {len(SCENES)} scenes", flush=True)
    else:
        audio_meta = json.loads(timings_path.read_text(encoding="utf-8"))

    if args.stage == "tts":
        return

    clips = [CLIPS_DIR / f"{sc['shot_id']}.mp4" for sc in SCENES]
    if args.stage in ("render_3d", "all"):
        print("=== STAGE 2: BLENDER 3D BATCH RENDER ON D: ===", flush=True)
        clips = render_3d_scenes(audio_meta["timings"], width=args.width, height=args.height, samples=args.samples)

    if args.stage == "render_3d":
        return

    final_mp4 = OUT_DIR / "final.mp4"
    if args.stage in ("composite", "all") or not final_mp4.exists():
        print("=== STAGE 3: AUDIO MIX, SUBTITLES & 3D THUMBNAIL COMPOSITE ===", flush=True)
        comp = composite_final_episode(audio_meta, clips, width=args.width, height=args.height)
    else:
        comp = {
            "final_mp4": final_mp4,
            "thumbnail": OUT_DIR / "thumbnail.jpg",
            "manifest": json.loads((OUT_DIR / "manifest.json").read_text(encoding="utf-8")),
            "total_sec": audio_meta["total_sec"],
        }

    if args.stage == "composite":
        return

    if args.stage in ("publish", "all"):
        print(f"=== STAGE 4: VALIDATE & PUBLISH TO YOUTUBE ({args.privacy}) ===", flush=True)
        pub_out = publish_to_youtube(comp, privacy=args.privacy)
        print("PUBLISH RESULT:", json.dumps(pub_out, indent=2, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
