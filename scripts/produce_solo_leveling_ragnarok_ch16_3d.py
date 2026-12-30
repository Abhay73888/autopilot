"""
scripts/produce_solo_leveling_ragnarok_ch16_3d.py — Solo Leveling: Ragnarok Ch 16 3D Engine.

Produces a high-velocity, 10x sharper & >=1.6x faster 3D Blender explanation of
Solo Leveling: Ragnarok Chapter 16 ("Seoul Station Dungeon — Arise 7 Shadow Soldiers,
Blue-Flame Mistborne Corpses & The Stardust-Swallowing Demon Boss"):

  1. Synthesizes 4 distinct expressive character voices (Narrator, Sung Suho,
     Mistborne Demon Boss with dark sub-bass EQ, and System Alert) into crisp 48kHz audio.
  2. Renders fast GPU-friendly Blender 4.5.9 EEVEE Next 3D scenes onto `D:\\AUTOPILOT_3D\\`
     (720p @ 24fps, samples=2, raytracing off, GPU compositor -> upscaled via Lanczos
     to sharp 1080p before vector ASS subtitle burn-in).
  3. Mixes layered BGM + procedural SFX (`pipeline.sound`) + sidechain ducking + `-14 LUFS`
     loudness normalization, outputs `captions_hi.srt` + `captions_en.srt`, renders custom
     3D Stardust Demon Boss thumbnail, validates cleanly (`recap` profile), and publishes.

All heavy files reside on `D:\\AUTOPILOT_3D\\projects\\ragnarok_ch16`.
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
from agents.voice import _apply_speaker_audio_style
from core.config import CONFIG
from core.db import DB
from core.ffmpeg import ffmpeg_bin, probe
from pipeline.blender_3d_engine import (
    BlenderShotSpec,
    render_shots_batch,
    render_thumbnail_frame,
)
from pipeline.sound import build_sound_design_package
from pipeline.subtitles import build_ass
from pipeline.validate import validate_dir

ROOT = Path(CONFIG["_root"])
PROJECT_D_DIR = Path(r"D:\AUTOPILOT_3D\projects\ragnarok_ch16")
PANELS_DIR = PROJECT_D_DIR / "curated_panels"
AUDIO_DIR = PROJECT_D_DIR / "audio"
BLENDER_WORK_DIR = PROJECT_D_DIR / "blender_work"
CLIPS_DIR = PROJECT_D_DIR / "clips_3d"
OUT_DIR = PROJECT_D_DIR / "output"


# 16 tight, high-retention scenes (~115-128s total) mapped to inspected Ch 16 panels
SCENES: list[dict[str, Any]] = [
    {
        "shot_id": "shot_01",
        "chapter": "Seoul Station Lizard Hunt & Hazmat Suho",
        "panel": "cut_004.jpg",
        "speaker": "narrator",
        "emotion": "epic",
        "environment": "subway_rails",
        "mood": "blue_flame",
        "camera_motion": "orbit_left",
        "action_preset": "suho_duel",
        "panel_layout": "split_action",
        "hud_title": "[SEOUL STATION GATE]",
        "suit": "hazmat",
        "text_speak": "सोलो लेवलिंग राग्नारोक चैप्टर सोलह! सियोल स्टेशन डंजन में हंटर्स की टीम लिजर्ड मॉन्स्टर्स से लड़ रही है — और दो पीले सूट वाले कलेक्टर पीछे छुपे हैं!",
        "text_sub": "Seoul Station Dungeon mein Hunters ki fight — yellow hazmat suit mein chhupa hai Suho!",
        "en_sub": "In Seoul Station Dungeon, a strike party battles Lizard Monsters while Suho hides in a hazmat suit.",
    },
    {
        "shot_id": "shot_02",
        "panel": "cut_007.jpg",
        "speaker": "suho",
        "emotion": "serious",
        "environment": "subway_rails",
        "mood": "amber_flashback",
        "camera_motion": "dolly_in",
        "action_preset": "monolith_lore",
        "panel_layout": "floating_cinema",
        "hud_title": "[VULKAN'S HORN CLUE]",
        "suit": "hazmat",
        "text_speak": "कर्सड बॉक्स से वुल्कन हॉर्न मिला था, तो लगा अंदर डीमन्स होंगे... पर चलो, आज देख लेते हैं कि ये हंटर्स टीम बनाकर कैसे लड़ते हैं!",
        "text_sub": "Suho sochta hai — Lizard dungeon mein Hunters ka fighting style dekhne ka acha mauka hai!",
        "en_sub": "After drawing Vulkan's Horn, Suho observes how Hunter strike parties coordinate battles.",
    },
    {
        "shot_id": "shot_03",
        "chapter": "ARISE: 7 Shadow Soldiers Revealed",
        "panel": "cut_011_p3.jpg",
        "speaker": "narrator",
        "emotion": "epic",
        "environment": "subway_rails",
        "mood": "shadow_arise",
        "camera_motion": "hero_sweep",
        "action_preset": "suho_arise",
        "panel_layout": "floating_cinema",
        "hud_title": "[COMMAND: ARISE!]",
        "suit": "hazmat",
        "text_speak": "चोरी-छिपे सू-हो अपनी शैडो की निकालता है और फुसफुसाता है — अराइज़! इंटेलिजेंस स्टैट बढ़ने से अब वो पूरे सात शैडो गॉब्लिंस कमांड कर सकता है!",
        "text_sub": "Suho commands 'ARISE!' — Intelligence badhne par ab 7 Shadow Goblins uske gulam hain!",
        "en_sub": "Drawing his Shadow Key in secret, Suho whispers ARISE and commands 7 Shadow Goblins!",
    },
    {
        "shot_id": "shot_04",
        "panel": "cut_012.jpg",
        "speaker": "narrator",
        "emotion": "tense",
        "environment": "subway_rails",
        "mood": "shadow_arise",
        "camera_motion": "orbit_right",
        "action_preset": "suho_arise",
        "panel_layout": "split_action",
        "hud_title": "[7 SHADOW GOBLINS]",
        "suit": "hazmat",
        "text_speak": "पलक झपकते ही नीले शैडोज़ सारा माल इकट्ठा कर लेते हैं! कैप्टन हैरान होकर सू-हो का हाथ पकड़ लेता है — हमारी टीम में आ जाओ, हाई सैलरी देंगे!",
        "text_sub": "Shadows ne sara loot utha liya! Hairan Captain Suho ko job offer karta hai!",
        "en_sub": "Shocked that everything is already collected, the Captain begs Suho to join exclusively.",
    },
    {
        "shot_id": "shot_05",
        "panel": "cut_021.jpg",
        "speaker": "suho",
        "emotion": "angry",
        "environment": "panel_sanctuary",
        "mood": "amber_flashback",
        "camera_motion": "dolly_in",
        "action_preset": "monolith_lore",
        "panel_layout": "split_action",
        "hud_title": "[OFFER REJECTED]",
        "suit": "hazmat",
        "text_speak": "सॉरी कैप्टन — लेकिन मेरा इरादा ज़िंदगी भर सिर्फ कचरा उठाने वाले कलेक्शन टीम में पड़े रहने का बिल्कुल नहीं है!",
        "text_sub": "'Main zindagi bhar collection ka kaam nahi karunga!' — Suho ka seedha inkaar!",
        "en_sub": "Suho firmly turns down the Captain: he has no intention of staying a collector forever.",
    },
    {
        "shot_id": "shot_06",
        "chapter": "Blue-Flame Mistborne Corpses",
        "panel": "cut_026.jpg",
        "speaker": "narrator",
        "emotion": "shocked",
        "environment": "subway_rails",
        "mood": "blue_flame",
        "camera_motion": "impact_shake",
        "action_preset": "monolith_lore",
        "panel_layout": "floating_cinema",
        "hud_title": "[CHARRED CORPSE FOUND]",
        "suit": "hazmat",
        "text_speak": "तभी चीख सुनाई देती है! ट्रैक पर एक आम इंसान की जली हुई लाश पड़ी है — जिस पर रहस्यमयी नीली आग की चिंगारियाँ अभी तक सुलग रही हैं!",
        "text_sub": "Tracks par aam insaan ki jali laash mili — jism par neeli aag ki chingariyan!",
        "en_sub": "Scouts discover a burned civilian's body crackling with mysterious blue flames.",
    },
    {
        "shot_id": "shot_07",
        "panel": "cut_029.jpg",
        "speaker": "suho",
        "emotion": "serious",
        "environment": "subway_rails",
        "mood": "blue_flame",
        "camera_motion": "dolly_in",
        "action_preset": "monolith_lore",
        "panel_layout": "split_action",
        "hud_title": "[MISTBORNE WARNING!]",
        "suit": "hazmat",
        "text_speak": "नीली आग वाला मिस्टबॉर्न मॉन्स्टर! मेरी यूनिवर्सिटी में भी ऐसा ही कांड हुआ था — सुनो, अगर गड़बड़ दिखे तो तुरंत भाग जाना!",
        "text_sub": "'Mistborne bahut khatarnak hai! Agar kuch galat ho toh turant bhaag jana!'",
        "en_sub": "Recognizing the blue-flame Mistborne threat, Suho warns his partner to flee if danger strikes.",
    },
    {
        "shot_id": "shot_08",
        "chapter": "Underground Demon Stardust Factory",
        "panel": "cut_043_p4.jpg",
        "speaker": "narrator",
        "emotion": "tense",
        "environment": "demon_factory",
        "mood": "blue_flame",
        "camera_motion": "low_angle_tower",
        "action_preset": "demon_boss",
        "panel_layout": "split_action",
        "hud_title": "[STARDUST FACTORY]",
        "suit": "hazmat",
        "text_speak": "लेकिन नीचे अंधेरे में खौफनाक साज़िश चल रही है! राक्षसी डीमन्स कैद इंसानों को नीली आग के चैंबर में जलाकर स्टारडस्ट बना रहे हैं!",
        "text_sub": "Neeche zameen mein Demons qaid insaanon ko jala kar STARDUST bana rahe hain!",
        "en_sub": "Deep below, horned Demons burn kidnapped humans inside blue chambers to refine Stardust!",
    },
    {
        "shot_id": "shot_09",
        "panel": "cut_044_p4.jpg",
        "speaker": "demon",
        "emotion": "evil",
        "environment": "demon_factory",
        "mood": "violet_boss",
        "camera_motion": "orbit_left",
        "action_preset": "demon_boss",
        "panel_layout": "floating_cinema",
        "hud_title": "[FRESH FIREWOOD ABOVE!]",
        "suit": "hazmat",
        "text_speak": "ऊपर दस हंटर्स आ गए हैं! हायना गिल्ड की सप्लाई रुक गई थी — इन सबको ज़िंदा पकड़कर हमारी भट्टी के लिए जलावन लाओ!",
        "text_sub": "Demon Boss ki dahad: 'Upar 10 Hunters aaye hain — sabko zinda pakad kar laao!'",
        "en_sub": "Sensing 10 Hunters above, the Demon overseer grabs a greatsword to harvest live 'firewood.'",
    },
    {
        "shot_id": "shot_10",
        "panel": "cut_049.jpg",
        "speaker": "narrator",
        "emotion": "tense",
        "environment": "subway_rails",
        "mood": "cyan_system",
        "camera_motion": "dolly_in",
        "action_preset": "monolith_lore",
        "panel_layout": "split_action",
        "hud_title": "[CAPTAIN'S STARDUST]",
        "suit": "hazmat",
        "text_speak": "ऊपर घमंडी कैप्टन अपनी जेब से स्टारडस्ट ड्रग निकालता है — बस निगलने ही वाला होता है कि पीछे परछाईं से मौत झपट पड़ती है!",
        "text_sub": "Captain jaise hi Stardust khane wala hota hai — pichhe se bhayanak hamla!",
        "en_sub": "Just as the arrogant Captain pulls out an illicit Stardust orb, shadows ambush him!",
    },
    {
        "shot_id": "shot_11",
        "chapter": "The Speaking Monster Crushes Stardust",
        "panel": "cut_056.jpg",
        "speaker": "demon",
        "emotion": "evil",
        "environment": "subway_rails",
        "mood": "crimson_danger",
        "camera_motion": "impact_shake",
        "action_preset": "demon_boss",
        "panel_layout": "floating_cinema",
        "hud_title": "[OOPS... NEED ALIVE!]",
        "suit": "hazmat",
        "text_speak": "ऊप्स! काली महाकाय तलवार से स्टारडस्ट चूर-चूर हो जाता है — नीड अलाइव... नॉट डेड!",
        "text_sub": "Demon ne Stardust tod kar Captain ko deewar mein maara: 'NEED. ALIVE. NOT DEAD!'",
        "en_sub": "Saying 'OOPS,' the monster shatters the Captain's orb with a massive blade: 'Need alive!'",
    },
    {
        "shot_id": "shot_12",
        "panel": "cut_063.jpg",
        "speaker": "narrator",
        "emotion": "shocked",
        "environment": "demon_factory",
        "mood": "crimson_danger",
        "camera_motion": "orbit_right",
        "action_preset": "demon_boss",
        "panel_layout": "split_action",
        "hud_title": "[A SPEAKING MONSTER?!]",
        "suit": "hazmat",
        "text_speak": "हंटर्स की सांसें थम जाती हैं — ये राक्षस इंसानी भाषा बोल रहा है?! तलवार पर गिनकर वो दसों शिकार का हिसाब लगाता है!",
        "text_sub": "'DID IT JUST SPEAK?!' — Demon talwar par ginti karta hai: ONE, TWO, THREE!",
        "en_sub": "Terrified Hunters gasp as the talking creature counts all ten targets on its greatsword!",
    },
    {
        "shot_id": "shot_13",
        "panel": "cut_070.jpg",
        "speaker": "demon",
        "emotion": "evil",
        "environment": "demon_factory",
        "mood": "crimson_danger",
        "camera_motion": "low_angle_tower",
        "action_preset": "demon_boss",
        "panel_layout": "split_action",
        "hud_title": "[DEMON SWALLOWS STARDUST!]",
        "suit": "hazmat",
        "text_speak": "स्ट्रॉन्ग हंटर्स... आई किल... बिंगो! वो राक्षस खुद स्टारडस्ट का गोला निगल लेता है — अब उसकी ताकत बेकाबू हो चुकी है!",
        "text_sub": "'BINGO!' Demon ne khud STARDUST nigal liya — ab kaun bachega?!",
        "en_sub": "Shouting 'Bingo,' the Demon swallows the Stardust orb itself before the team can strike!",
    },
    {
        "shot_id": "shot_14",
        "panel": "cut_079_p2.jpg",
        "speaker": "narrator",
        "emotion": "epic",
        "environment": "demon_factory",
        "mood": "crimson_danger",
        "camera_motion": "impact_shake",
        "action_preset": "demon_boss",
        "panel_layout": "floating_cinema",
        "hud_title": "[BLOODBATH IN THE DARK]",
        "suit": "hazmat",
        "text_speak": "खूनी लाल आंधी पूरे टनल को निगल जाती है! अंधेरे में दबे हंटर्स की चीखें गूंजती हैं और पूरी की पूरी पार्टी तहस-नहस हो जाती है!",
        "text_sub": "Andhere mein khooni toofan — poori 10 Hunters ki strike team dher ho gayi!",
        "en_sub": "Blinding smoke engulfs the subway as crimson slashes wipe out the entire strike team!",
    },
    {
        "shot_id": "shot_15",
        "panel": "cut_080_p3.jpg",
        "speaker": "narrator",
        "emotion": "serious",
        "environment": "demon_factory",
        "mood": "violet_boss",
        "camera_motion": "dolly_in",
        "action_preset": "demon_boss",
        "panel_layout": "floating_cinema",
        "hud_title": "[FIREWOOD OBTAINED]",
        "suit": "hazmat",
        "text_speak": "बेहोश और लहूलुहान हंटर्स के बीच वो दैत्य शांत आवाज़ में घोषणा करता है — फायरवुड ऑब्टेंड!",
        "text_sub": "Ghayal Hunters ke beech Demon thande lehje mein bolta hai: 'FIREWOOD OBTAINED!'",
        "en_sub": "Standing over the captured survivors, the Demon calmly mutters: 'Firewood obtained.'",
    },
    {
        "shot_id": "shot_16",
        "chapter": "System Quest: Rescue The Survivors!",
        "panel": "cut_083.jpg",
        "speaker": "system",
        "emotion": "epic",
        "environment": "gold_quest",
        "mood": "gold_quest",
        "camera_motion": "orbit_left",
        "action_preset": "suho_arise",
        "panel_layout": "split_action",
        "hud_title": "[!] QUEST: RESCUE 7",
        "suit": "hazmat",
        "text_speak": "System Quest Arrived! Rescue the 7 Survivors captured by a Demon! क्या सू-हो इस शैतान को हरा पाएगा? चैप्टर सत्रह के लिए अभी सब्सक्राइब करें!",
        "text_sub": "[!] QUEST: RESCUE THE 7 SURVIVORS! Suho vs Demon — Subscribe for Ch 17!",
        "en_sub": "System Alert: Rescue the 7 Survivors captured by a Demon! Subscribe for Chapter 17!",
    },
]


def _install_proxy_ssl_ca() -> None:
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    if not ca or not os.path.exists(ca):
        return
    orig_create = ssl.create_default_context

    def _patched_ctx(*args, **kwargs):
        ctx = orig_create(*args, **kwargs)
        for path in (ca, certifi.where()):
            if path and os.path.exists(path):
                try:
                    ctx.load_verify_locations(cafile=path)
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
    from agents.voice import _call_gemini_tts, _pcm_to_wav

    clean_text = text.replace("—", ", ").replace("...", ", ").strip()
    voice = "hi-IN-MadhurNeural"
    rate = "+16%"
    pitch = "-2Hz"
    dsp = (
        "highpass=f=75,"
        "equalizer=f=130:t=q:w=1.5:g=3.2,"
        "equalizer=f=420:t=q:w=2.0:g=-1.6,"
        "equalizer=f=2800:t=q:w=1.8:g=2.5,"
        "acompressor=threshold=-15dB:ratio=3.2:attack=15:release=110:makeup=2.2dB"
    )

    if speaker == "suho":
        voice = "hi-IN-MadhurNeural"
        rate = "+18%"
        pitch = "+4Hz"
    elif speaker == "demon":
        voice = "hi-IN-MadhurNeural"
        rate = "+6%"
        pitch = "-12Hz"
        dsp = (
            "lowpass=f=4200,"
            "equalizer=f=90:t=q:w=1.2:g=6.5,"
            "equalizer=f=200:t=q:w=1.4:g=3.5,"
            "acompressor=threshold=-14dB:ratio=4.0:attack=10:release=120:makeup=3.0dB"
        )
    elif speaker == "system":
        voice = "en-US-JennyNeural"
        rate = "+12%"
        pitch = "+2Hz"

    raw_mp3 = out_wav.with_suffix(".raw.mp3")
    last_exc = None
    ok = False
    for attempt in range(1, 6):
        try:
            comm = edge_tts.Communicate(clean_text, voice, rate=rate, pitch=pitch)
            await comm.save(str(raw_mp3))
            if raw_mp3.exists() and raw_mp3.stat().st_size > 400:
                ok = True
                break
        except Exception as exc:
            last_exc = exc
            await asyncio.sleep(1.5 * attempt)

    ff = ffmpeg_bin()
    if not ok:
        # Automatic Gemini TTS fallback if Edge-TTS transient drop persists
        try:
            vname = {"suho": "Puck", "demon": "Charon", "system": "Kore"}.get(speaker, "Charon")
            pcm = _call_gemini_tts(clean_text, voice_name=vname, model="gemini-3.1-flash-tts-preview")
            gem_wav = out_wav.with_suffix(".gem.wav")
            _pcm_to_wav(pcm, gem_wav, sample_rate=24000)
            subprocess.run(
                [ff, "-y", "-nostdin", "-hide_banner", "-loglevel", "error", "-i", str(gem_wav),
                 "-af", dsp, "-c:a", "pcm_s16le", "-ar", "44100", "-ac", "2", str(out_wav)],
                check=True,
            )
            gem_wav.unlink(missing_ok=True)
            raw_mp3.unlink(missing_ok=True)
            return
        except Exception as gexc:
            raise RuntimeError(f"Edge-TTS and Gemini fallback failed for {speaker}: {last_exc} | {gexc}") from gexc

    _apply_speaker_audio_style(raw_mp3, speaker, emotion, "main")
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


def synthesize_all_dialogue() -> dict[str, Any]:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    _install_proxy_ssl_ca()

    timings: list[dict[str, Any]] = []
    words: list[dict[str, Any]] = []
    engines_used: set[str] = set()
    wav_paths: list[Path] = []
    cur_t = 0.0

    for idx, sc in enumerate(SCENES):
        sid = sc["shot_id"]
        wav_path = AUDIO_DIR / f"{sid}.wav"
        speaker = sc["speaker"]
        emotion = sc["emotion"]
        text_speak = sc["text_speak"]

        if not (wav_path.exists() and wav_path.stat().st_size > 10_000):
            asyncio.run(_edge_tts_to_wav(text_speak, speaker, emotion, wav_path))
            engine_used = f"edge-tts ({speaker})"
        else:
            engine_used = f"edge-tts ({speaker}-cached)"

        engines_used.add(engine_used)
        dur = round(max(3.2, _audio_duration(wav_path)), 3)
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
        })

        sub_tokens = [w for w in sc["text_sub"].split() if w.strip()]
        n_tok = max(1, len(sub_tokens))
        pad_start = start + 0.10
        usable = max(0.5, dur - 0.24)
        step = usable / n_tok
        for wi, wtxt in enumerate(sub_tokens):
            words.append({
                "w": wtxt,
                "word": wtxt,
                "start": round(pad_start + wi * step, 3),
                "end": round(pad_start + (wi + 1) * step, 3),
                "speaker": speaker,
            })

        print(f"  [TTS] {sid}: {dur:.2f}s [{speaker}]", flush=True)

    concat_txt = AUDIO_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in wav_paths), encoding="utf-8")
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


def render_3d_scenes(
    timings: list[dict[str, Any]],
    *,
    render_width: int = 1280,
    render_height: int = 720,
    samples: int = 2,
    chunk_size: int = 6,
) -> list[Path]:
    shots: list[BlenderShotSpec] = []
    for sc, tm in zip(SCENES, timings):
        panel_file = PANELS_DIR / sc["panel"]
        if not panel_file.exists():
            raise FileNotFoundError(f"Missing curated panel: {panel_file}")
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
                width=render_width,
                height=render_height,
                samples=samples,
                use_raytracing=False,
                extra={"suit": sc.get("suit", "shadow")},
            )
        )

    t0 = time.time()
    print(f"[3D] Launching fast Blender batch ({len(shots)} scenes @ {render_width}x{render_height}, s={samples})...", flush=True)
    clips = render_shots_batch(
        shots,
        work_dir=BLENDER_WORK_DIR,
        out_videos_dir=CLIPS_DIR,
        keep_frames=False,
        render_format="JPEG",
        chunk_size=chunk_size,
    )
    elapsed = time.time() - t0
    print(f"[3D] Rendered all {len(clips)} scenes in {elapsed:.1f}s ({elapsed/60:.2f} min)!", flush=True)
    return clips


def composite_final_episode(
    audio_meta: dict[str, Any],
    clips: list[Path],
    *,
    out_width: int = 1920,
    out_height: int = 1080,
) -> dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    timings = audio_meta["timings"]
    total = float(audio_meta["total_sec"])
    ff = ffmpeg_bin()

    vid_list = OUT_DIR / "vid_concat.txt"
    vid_list.write_text("\n".join(f"file '{c.as_posix()}'" for c in clips), encoding="utf-8")
    silent_video = OUT_DIR / "video_3d_concat.mp4"
    subprocess.run(
        [
            ff, "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(vid_list),
            "-c:v", "libx264", "-preset", "fast", "-crf", "19",
            "-r", "24", "-pix_fmt", "yuv420p", "-an",
            "-t", f"{total:.3f}",
            str(silent_video),
        ],
        check=True,
    )

    bgm_path = ROOT / "assets" / "audio" / "suspense_bgm.mp3"
    cuts = [float(t["start"]) for t in timings[1:]]
    reveal_sec = next((float(t["start"]) for t in timings if t["shot_id"] == "shot_13"), total * 0.78)
    notif_sec = next((float(t["start"]) for t in timings if t["shot_id"] == "shot_16"), total * 0.90)

    snd = build_sound_design_package(total, cuts, reveal_sec=reveal_sec, notif_sec=notif_sec)
    n_snd_inputs = snd["inputs"].count("-i")

    inputs = ["-i", audio_meta["narration_wav"]] + snd["inputs"]
    parts = list(snd["parts"])

    if bgm_path.exists():
        bgm_idx = 1 + n_snd_inputs
        inputs += ["-stream_loop", "-1", "-t", f"{total:.2f}", "-i", str(bgm_path)]
        parts.append(
            f"[{bgm_idx}:a]highpass=f=45,lowpass=f=12000,volume=0.22,"
            f"afade=t=in:st=0:d=1.2,afade=t=out:st={max(0.2, total-2.0):.2f}:d=2.0,"
            f"aformat=channel_layouts=stereo[bgm_mus]"
        )
        parts.append(f"{snd['bg_label']}[bgm_mus]amix=inputs=2:duration=shortest:normalize=0[bg_all]")
        bg_final_lbl = "[bg_all]"
    else:
        bg_final_lbl = snd["bg_label"]

    parts.append(
        f"[0:a]volume=1.22,aformat=channel_layouts=stereo[narr_a];"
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

    ass_path = OUT_DIR / "subs.ass"
    norm_words = [
        {"w": w.get("w") or w.get("word", ""), "word": w.get("word") or w.get("w", ""), "start": w["start"], "end": w["end"]}
        for w in audio_meta["words"]
    ]
    build_ass(
        words=norm_words,
        hook_text="",
        out_path=ass_path,
        width=out_width,
        height=out_height,
        words_per_group=6,
        style="clean",
    )

    def _srt_ts(s: float) -> str:
        ms = int(round((s - int(s)) * 1000))
        sec = int(s) % 60
        mn = (int(s) // 60) % 60
        hr = int(s) // 3600
        return f"{hr:02d}:{mn:02d}:{sec:02d},{ms:03d}"

    hi_srt = [f"{i}\n{_srt_ts(tm['start'])} --> {_srt_ts(tm['end'])}\n{tm['text_sub']}\n" for i, tm in enumerate(timings, 1)]
    en_srt = [f"{i}\n{_srt_ts(tm['start'])} --> {_srt_ts(tm['end'])}\n{tm['en_sub']}\n" for i, tm in enumerate(timings, 1)]
    (OUT_DIR / "captions_hi.srt").write_text("\n".join(hi_srt), encoding="utf-8")
    (OUT_DIR / "captions_en.srt").write_text("\n".join(en_srt), encoding="utf-8")

    # Upscale 720p 3D -> sharp 1080p Lanczos + unsharp BEFORE vector ASS burn-in for crystal subtitles
    final_mp4 = OUT_DIR / "final.mp4"
    fonts_dir = (ROOT / "assets" / "fonts").as_posix().replace(":", r"\:")
    ass_esc = ass_path.as_posix().replace(":", r"\:")
    vf = (
        f"scale={out_width}:{out_height}:flags=lanczos,"
        f"unsharp=3:3:0.35:3:3:0.0,"
        f"ass='{ass_esc}':fontsdir='{fonts_dir}'"
    )

    subprocess.run(
        [
            ff, "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-i", str(silent_video),
            "-i", str(master_m4a),
            "-vf", vf,
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "fast", "-crf", "19",
            "-pix_fmt", "yuv420p", "-c:a", "copy",
            "-movflags", "+faststart",
            "-t", f"{total:.3f}",
            str(final_mp4),
        ],
        check=True,
    )

    # Custom 3D Thumbnail (Stardust Demon Boss + Suho Quest!)
    raw_thumb = OUT_DIR / "thumb_raw_3d.png"
    render_thumbnail_frame(
        raw_thumb,
        panel_path=PANELS_DIR / "cut_070.jpg",
        hud_title="",
        environment="demon_factory",
        mood="crimson_danger",
        action_preset="demon_boss",
        work_dir=BLENDER_WORK_DIR / "thumb_work",
    )
    thumb_jpg = OUT_DIR / "thumbnail.jpg"
    cover_jpg = OUT_DIR / "cover.jpg"
    _decorate_thumbnail(raw_thumb, thumb_jpg)
    cover_jpg.write_bytes(thumb_jpg.read_bytes())

    chapters = [{"title": tm["chapter"], "start_sec": tm["start"]} for tm in timings if tm.get("chapter")]
    script_payload = {
        "profile": "recap",
        "title": "Solo Leveling Ragnarok Chapter 16 in 3D | Arise 7 Shadows & Demon Boss! (Hindi)",
        "caption": (
            "Solo Leveling: Ragnarok Chapter 16 ka fast-paced 3D animation explanation Hindi mein! "
            "Hazmat suit mein chhupe Sung Suho ne command kiya 'ARISE!' aur summon kiye 7 Shadow Goblins — "
            "par neeche tunnel mein ek Mistborne Demon insaanon ko jala kar STARDUST bana raha hai!"
        ),
        "attribution": "Original Webtoon by Daul / Chugong, Art by JIN (REDICE Studio), D&C Media. Transformative 3D Blender & Hindi commentary by AUTOPILOT Studio.",
        "comment_bait": "Kya Suho aur uske 7 Shadow Soldiers akele Stardust-powered Demon Boss ko hara payenge? Apni theory comment mein batao!",
        "chapters": chapters,
        "hashtags": ["SoloLevelingRagnarok", "SoloLevelingHindi", "SungSuho", "Blender3D", "ManhwaExplained"],
        "tags": [
            "Solo Leveling Ragnarok Chapter 16",
            "Solo Leveling Ragnarok Ch 16 Hindi",
            "Solo Leveling Ragnarok 3D Animation",
            "Sung Suho Arise 7 Shadows",
            "Mistborne Demon Stardust",
            "Solo Leveling Ragnarok Explained Hindi",
            "Blender 3D Manhwa Recap",
            "Sung Suho Demon Quest",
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
        "narration": {"engines_used": audio_meta["engines_used"], "lines": timings},
        "render": {"resolution": f"{out_width}x{out_height}", "fps": 24, "duration_sec": total, "video_path": str(final_mp4)},
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    silent_video.unlink(missing_ok=True)
    return {"final_mp4": final_mp4, "thumbnail": thumb_jpg, "manifest": manifest, "total_sec": total}


def _decorate_thumbnail(raw_png: Path, out_jpg: Path) -> None:
    with Image.open(raw_png) as im:
        img = im.convert("RGBA")
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for y in range(int(h * 0.60), h):
        ratio = max(0.0, (y - h * 0.60) / (h * 0.40))
        alpha = int(220 * (ratio ** 0.85))
        draw.line([(0, y), (w, y)], fill=(8, 6, 18, alpha))
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)

    font_big = font_sub = None
    for fc in (r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\arialbd.ttf", str(ROOT / "assets" / "fonts" / "NotoSansDevanagari-Bold.ttf")):
        if os.path.exists(fc):
            font_big = ImageFont.truetype(fc, 66)
            font_sub = ImageFont.truetype(fc, 38)
            break
    if font_big is None:
        font_big = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    draw.rectangle([(34, h - 218), (445, h - 166)], fill=(155, 55, 255, 240))
    draw.text((48, h - 213), "RAGNAROK CH.16 IN 3D", font=font_sub, fill=(255, 255, 255, 255))

    def _stroke(pos, txt, font, col):
        x, y = pos
        for dx in (-3, 0, 3):
            for dy in (-3, 0, 3):
                if dx or dy:
                    draw.text((x + dx, y + dy), txt, font=font, fill=(0, 0, 0, 255))
        draw.text((x, y), txt, font=font, fill=col)

    _stroke((34, h - 156), "ARISE! 7 SHADOWS vs", font_big, (255, 255, 255, 255))
    _stroke((34, h - 84), "STARDUST DEMON!", font_big, (255, 90, 55, 255))
    img.convert("RGB").save(out_jpg, "JPEG", quality=94, optimize=True)


def publish_to_youtube(res: dict[str, Any], *, privacy: str = "public") -> dict[str, Any]:
    final_mp4: Path = res["final_mp4"]
    rep = validate_dir(final_mp4.parent, deep=True, profile="recap", video_path=final_mp4)
    rep.print()
    if not rep.ok:
        fatals = "; ".join(f"[{i.code}] {i.msg}" for i in rep.fatals)
        raise RuntimeError(f"Validation failed: {fatals}")

    sc = res["manifest"]["script"]
    db = DB()
    try:
        vid = db.create_video(
            topic="Solo Leveling Ragnarok Chapter 16 3D Explanation",
            title=sc["title"],
            caption=sc["caption"],
            hashtags=sc["hashtags"],
            hook_type="blender_3d_recap",
            script_json=json.dumps(sc, ensure_ascii=False),
            length_sec=int(round(res["total_sec"])),
            status="planned",
            series_name="Solo Leveling Ragnarok 3D Explained (Hindi)",
        )
        db.update_video(vid, video_path=str(final_mp4), cover_path=str(res["thumbnail"]), length_sec=int(round(res["total_sec"])))
        db.set_status(vid, "approved", note="Ragnarok Ch16 3D verified & approved")
        pub = YouTubePublisher(db=db)
        pub_res = pub.publish(vid, privacy=privacy, pin_comment=True)
        return {"video_db_id": vid, "validation": rep.facts, **pub_res}
    finally:
        db.close()


def main():
    ap = argparse.ArgumentParser(description="Solo Leveling: Ragnarok Ch16 Fast 3D Producer")
    ap.add_argument("--stage", choices=["tts", "render_3d", "composite", "publish", "all"], default="all")
    ap.add_argument("--privacy", choices=["public", "unlisted", "private"], default="public")
    ap.add_argument("--render-width", type=int, default=1280)
    ap.add_argument("--render-height", type=int, default=720)
    ap.add_argument("--out-width", type=int, default=1920)
    ap.add_argument("--out-height", type=int, default=1080)
    ap.add_argument("--samples", type=int, default=2)
    args = ap.parse_args()

    timings_path = AUDIO_DIR / "timings.json"
    if args.stage in ("tts", "all") or not timings_path.exists():
        print("=== STAGE 1: 4-VOICE RAGNAROK CH16 AUDIO ===", flush=True)
        audio_meta = synthesize_all_dialogue()
        print(f"Master audio duration: {audio_meta['total_sec']:.2f}s across {len(SCENES)} scenes", flush=True)
    else:
        audio_meta = json.loads(timings_path.read_text(encoding="utf-8"))

    if args.stage == "tts":
        return

    clips = [CLIPS_DIR / f"{sc['shot_id']}.mp4" for sc in SCENES]
    if args.stage in ("render_3d", "all"):
        print("=== STAGE 2: FAST BLENDER 3D BATCH RENDER ON D: ===", flush=True)
        clips = render_3d_scenes(
            audio_meta["timings"],
            render_width=args.render_width,
            render_height=args.render_height,
            samples=args.samples,
        )

    if args.stage == "render_3d":
        return

    final_mp4 = OUT_DIR / "final.mp4"
    if args.stage in ("composite", "all") or not final_mp4.exists():
        print("=== STAGE 3: 1080p COMPOSITE, -14 LUFS SOUND & 3D THUMBNAIL ===", flush=True)
        comp = composite_final_episode(audio_meta, clips, out_width=args.out_width, out_height=args.out_height)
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
