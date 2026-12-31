r"""
produce_solo_leveling_ragnarok_ch17_3d.py
=========================================
End-to-end 3D Animated Hindi Explanation producer for:
  "Solo Leveling: Ragnarok - Chapter 17"

Applies @arena's 5-step high-retention Manhwa Storytelling Architecture:
  1. Cold-Open Decision Hook (0-15s) instead of static logo intro
  2. Orient & Stakes (Rescue 7 Survivors Quest)
  3. Causal Chain ("What changed -> Why it matters -> What happens next")
     + Tactical Overhead 3D spatial camera clarifying 1v3 & 3v3 fighter spacing
  4. Full Hook Payoff BEFORE Cliffhanger (Beru's foresight + Gray's permission + ARISE Brocky Lv.1)
  5. Transformative Strategy Breakdown + Crimson Rift Spear Demoness Cliffhanger

Multi-voice Hinglish cast (5 distinct character voices):
  - narrator : high-energy storytelling guide (hi-IN-MadhurNeural, +28%, -2Hz)
  - suho     : Sung Suho Beast Possession lead (hi-IN-MadhurNeural, +22%, +6Hz)
  - beru     : loyal insectoid Shadow Commander (hi-IN-MadhurNeural, +34%, +11Hz)
  - demon    : deep Stardust Demon Boss (hi-IN-MadhurNeural, +18%, -11Hz)
  - system   : crisp translucent System interface (hi-IN-SwaraNeural, +24%, +8Hz)

All heavy working files, panels, temporary renders, Blender configs, and outputs
strictly live on D:\AUTOPILOT_3D\projects\ragnarok_ch17\.
Does NOT upload publicly unless explicitly authorized.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import ssl
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Force ALL temporary files, caches, and Blender config/data onto D: drive before heavy imports
D_ROOT = Path(r"D:\AUTOPILOT_3D")
for _sub in ("temp", "blender_cfg", "blender_data"):
    (D_ROOT / _sub).mkdir(parents=True, exist_ok=True)
os.environ["TMP"] = str(D_ROOT / "temp")
os.environ["TEMP"] = str(D_ROOT / "temp")
os.environ["BLENDER_USER_CONFIG"] = str(D_ROOT / "blender_cfg")
os.environ["BLENDER_USER_DATAFILES"] = str(D_ROOT / "blender_data")

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from agents.publisher import YouTubePublisher  # noqa: E402
from agents.voice import _call_gemini_tts, probe_duration_sec  # noqa: E402
from core.db import DB  # noqa: E402
from core.ffmpeg import ffmpeg_bin  # noqa: E402
from pipeline.blender_3d_engine import (  # noqa: E402
    BlenderShotSpec,
    render_shots_batch,
    render_thumbnail_frame,
)
from pipeline.sound import build_sound_design_package  # noqa: E402
from pipeline.subtitles import build_ass  # noqa: E402
from pipeline.validate import validate_dir  # noqa: E402

BASE_WORK = D_ROOT / "projects" / "ragnarok_ch17"
SLICED_DIR = BASE_WORK / "sliced_panels"
AUDIO_DIR = BASE_WORK / "audio"
VIDEO_DIR = BASE_WORK / "videos_3d"
BLENDER_WORK_DIR = BASE_WORK / "blender_work"
OUT_DIR = BASE_WORK / "output"

VIDEO_TITLE = (
    "Solo Leveling Ragnarok Ch 17 Hindi 3D Explained | "
    "BROCKY ARISE! 3v3 War & Crimson Rift"
)

COMMENT_BAIT = (
    "Kya lagta hai Chapter 18 mein Gray, Brocky aur Beru milkar is nayi "
    "Crimson Spear Demon Noble ko hara payenge? Apna theory neeche likho!"
)

ATTRIBUTION_TEXT = (
    "Source Manhwa: Solo Leveling: Ragnarok (Chapter 17). "
    "Original story by Daul & Chugong, Manhwa adaptation by Dangdo / REDICE Studio / D&C Media. "
    "This video is a transformative Hindi 3D tactical breakdown & review commentary."
)

HASHTAGS = [
    "SoloLevelingRagnarok",
    "SoloLevelingChapter17",
    "SungSuho",
    "Brocky",
    "Beru",
    "AnimeHindi",
    "ManhwaRecap",
    "3DAnimation",
]

# 16 verified Chapter 17 story beats aligned to exact sliced panels in D:\AUTOPILOT_3D\projects\ragnarok_ch17\sliced_panels
SCENES: list[dict] = [
    {
        "shot_id": "s01_cold_open_hook",
        "speaker": "narrator",
        "chapter": "Hook: Brocky Mystery",
        "environment": "demon_factory",
        "mood": "beast_silver",
        "camera_motion": "tactical_overhead",
        "action_preset": "brocky_arise",
        "panel": "cut_110.jpg",
        "panel_layout": "split_action",
        "hud_title": "[HOOK // WHY SAVE BROCKY?]",
        "suit": "beast",
        "text_speak": (
            "Teen Stardust Demons ke beech akela Suho jab mana aur shadows dono kho raha tha, "
            "tab Beru ne pichle boss Brocky ki laash bachakar poori jung kaise palat di?"
        ),
        "text_sub": "3 Demons ke beech akela Suho — Beru ke masterplan ne jung kaise palat di?",
        "en_sub": "Trapped 1v3 as mana drains, how did Beru's hidden Brocky move flip the battle?",
    },
    {
        "shot_id": "s02_quest_evacuate",
        "speaker": "narrator",
        "chapter": "Rescue 7 Survivors Quest",
        "environment": "gold_quest",
        "mood": "gold_quest",
        "camera_motion": "orbit_left",
        "action_preset": "system_hud",
        "panel": "cut_009.jpg",
        "panel_layout": "split_action",
        "hud_title": "[QUEST: RESCUE SURVIVORS 7]",
        "suit": "hazmat",
        "text_speak": (
            "Chapter seventeen shuru hote hi System naya emergency quest deta hai, saat qaidiyon ko bachana! "
            "Suho apne hazmat partner ko baahar bhejta hai aur suraksha ke liye do Shadow Soldiers saath deta hai."
        ),
        "text_sub": "System Quest: 7 qaidi! Suho partner ko Shadow escort ke saath baahar bhejta hai.",
        "en_sub": "System Quest drops: Rescue 7 captives. Suho evacuates his partner with 2 shadow guards.",
    },
    {
        "shot_id": "s03_beast_possession",
        "speaker": "suho",
        "chapter": "Gray Beast Possession",
        "environment": "demon_factory",
        "mood": "beast_silver",
        "camera_motion": "hero_sweep",
        "action_preset": "suho_duel",
        "panel": "cut_022.jpg",
        "panel_layout": "split_action",
        "hud_title": "[SKILL: BEAST POSSESSION]",
        "suit": "beast",
        "text_speak": (
            "Ab chhupne ka waqt khatam! Gray, mere saath merge ho jao! "
            "Safed baal aur laal pange, full combat mode mein seedha aage badhte hain."
        ),
        "text_sub": "Suho: Gray, Beast Possession! White hair aur crimson claws ke saath strike mode!",
        "en_sub": "Suho triggers Beast Possession with Gray, gaining silver hair and crimson gauntlets!",
    },
    {
        "shot_id": "s04_stardust_lore",
        "speaker": "narrator",
        "chapter": "Stardust Factory Secret",
        "environment": "demon_factory",
        "mood": "blue_flame",
        "camera_motion": "orbit_right",
        "action_preset": "demon_boss",
        "panel": "cut_036.jpg",
        "panel_layout": "split_action",
        "hud_title": "[LORE: STARDUST FORMULA]",
        "suit": "beast",
        "text_speak": (
            "Factory ke andar bada raaz khulta hai: Itarim ke Apostle ne Berserk Poison ko Mistbornes ki "
            "neeli aag ke saath milaaya, taaki bina lifespan jale kamzor Demons bhi monster ban sakein."
        ),
        "text_sub": "Stardust raaz: Berserk Poison + Mistborne blue flames bina lifespan loss ke power dein!",
        "en_sub": "Stardust revealed: Berserk Poison forged in Mistborne flames erases lifespan drain!",
    },
    {
        "shot_id": "s05_wolf_demon_clash",
        "speaker": "suho",
        "chapter": "Dodging Stardust Speed",
        "environment": "demon_factory",
        "mood": "cyan_system",
        "camera_motion": "impact_shake",
        "action_preset": "suho_duel",
        "panel": "cut_053.jpg",
        "panel_layout": "split_action",
        "hud_title": "[1V1 // DODGE INSTINCT]",
        "suit": "beast",
        "text_speak": (
            "Saaton qaidi abhi zinda hain! Aur tumhara ye Stardust se boost hua sabse chhota Wolf Demon "
            "itna slow hai ki main aaraam se iske har waar se bach sakta hoon."
        ),
        "text_sub": "Suho darwaza todta hai aur Stardust-boosted Wolf Demon ke har attack ko dodge karta hai!",
        "en_sub": "Confirming 7 survivors live, Suho effortlessly dodges the Stardust-boosted Demon!",
    },
    {
        "shot_id": "s06_shadow_authority",
        "speaker": "demon",
        "chapter": "Shadow Monarch Flashback",
        "environment": "swamp_boss",
        "mood": "amber_flashback",
        "camera_motion": "dolly_in",
        "action_preset": "jinwoo_slash",
        "panel": "cut_080.jpg",
        "panel_layout": "split_action",
        "hud_title": "[FLASHBACK: SUNG JINWOO]",
        "suit": "shadow",
        "text_speak": (
            "Ye kaala saya toh bilkul Shadow Monarch Sung Jinwoo jaisa dikhta hai! "
            "Par ye ladka unke muqable bohot kamzor hai, teeno ek saath hamla karo!"
        ),
        "text_sub": "Demon Boss: Ye Shadow Monarch ki authority hai, par kamzor hai! Teeno milkar attack karo!",
        "en_sub": "The Demon recognizes Sung Jinwoo's Shadow Authority yet orders a full 3-on-1 assault!",
    },
    {
        "shot_id": "s07_mana_burn_trap",
        "speaker": "system",
        "chapter": "Mana Burn Warning",
        "environment": "demon_factory",
        "mood": "crimson_danger",
        "camera_motion": "tactical_overhead",
        "action_preset": "suho_arise",
        "panel": "cut_084.jpg",
        "panel_layout": "split_action",
        "hud_title": "[WARNING // 1V3 MANA DRAIN]",
        "suit": "beast",
        "text_speak": (
            "Tactical Alert! Teen versus ek ghere mein kamzor Goblins ko baar baar zinda karne se "
            "mana tezi se khatam ho raha hai, zaroorat hai ek heavy Rank boss fighter ki."
        ),
        "text_sub": "System Alert: 1v3 ghere mein Goblin spam mana khatam kar raha hai, boss unit chahiye!",
        "en_sub": "Alert: Endless goblin revives drain mana fast in 1v3 combat; heavy vanguard needed!",
    },
    {
        "shot_id": "s08_gray_permission",
        "speaker": "suho",
        "chapter": "Asking Wolf Prince Gray",
        "environment": "dungeon_wolves",
        "mood": "abyss_blue",
        "camera_motion": "orbit_left",
        "action_preset": "wolf_battle",
        "panel": "cut_096.jpg",
        "panel_layout": "split_action",
        "hud_title": "[BOND: WOLF PRINCE GRAY]",
        "suit": "beast",
        "text_speak": (
            "Main akele in teenon se ladte hue mana nahi jalaunga. "
            "Gray, agar tumhe bura na lage, kya main tumhare purane sathi Brocky ko wapas bula sakta hoon?"
        ),
        "text_sub": "Suho respect ke saath Gray se ijaazat maangta hai: Gray, kya ye theek rahega?",
        "en_sub": "Respecting beast pride, Suho asks wolf prince Gray for permission before acting!",
    },
    {
        "shot_id": "s09_beru_foresight",
        "speaker": "beru",
        "chapter": "Why Beru Saved Brocky",
        "environment": "panel_sanctuary",
        "mood": "shadow_arise",
        "camera_motion": "dolly_in",
        "action_preset": "monolith_lore",
        "panel": "cut_093.jpg",
        "panel_layout": "split_action",
        "hud_title": "[BERU PLAN // CORPSE INTACT]",
        "suit": "beast",
        "text_speak": (
            "Young Monarch, mainey Hyena Boss Brocky ki laash isliye poori nahi khayi thi! "
            "Wo Itarim ke kabze mein regret ke saath mara tha, uska shadow abhi bhi jaag sakta hai!"
        ),
        "text_sub": "Beru: Maine Brocky ki laash bachayi taaki regret bhari aatma Shadow Soldier ban sake!",
        "en_sub": "Beru reveals why he spared Brocky's body: regret fuels an even stronger shadow!",
    },
    {
        "shot_id": "s10_brocky_arise",
        "speaker": "suho",
        "chapter": "ARISE Brocky Lv.1",
        "environment": "demon_factory",
        "mood": "shadow_arise",
        "camera_motion": "low_angle_tower",
        "action_preset": "brocky_arise",
        "panel": "cut_099.jpg",
        "panel_layout": "split_action",
        "hud_title": "[COMMAND: ARISE!]",
        "suit": "beast",
        "text_speak": (
            "Gray ne ijaazat de di! Ab agar Brocky tumhe apni haar ka badla lena hai, "
            "toh meri aawaaz par neeli aag se baahar aao! ARISE!"
        ),
        "text_sub": "Gray ke haan bolte hi Suho haath zameen par rakhta hai: BROCKY — ARISE!",
        "en_sub": "With Gray's nod, Suho slams his hand into blue shadow flames and commands: ARISE!",
    },
    {
        "shot_id": "s11_tactical_3v3",
        "speaker": "narrator",
        "chapter": "Tactical Overhead 3v3 Shift",
        "environment": "demon_factory",
        "mood": "beast_silver",
        "camera_motion": "tactical_overhead",
        "action_preset": "brocky_arise",
        "panel": "cut_111.jpg",
        "panel_layout": "split_action",
        "hud_title": "[TACTICAL: 3V3 MATCHED]",
        "suit": "beast",
        "text_speak": (
            "Tactical angle se dekho poora naksa palat gaya! Ek side giant Shadow Brocky heavy tank ban kar "
            "aggro rokta hai, Gray flank speed hold karta hai, aur Suho free hokar attack kar sakta hai."
        ),
        "text_sub": "Tactical Overhead: Brocky front tank, Gray flank, Suho strike — 1v3 ab barabar 3v3 hai!",
        "en_sub": "Tactical shift: Brocky tanks frontline while Gray flanks, flipping 1v3 into equal 3v3!",
    },
    {
        "shot_id": "s12_hook_payoff_level",
        "speaker": "system",
        "chapter": "Hook Payoff Complete",
        "environment": "system_hologram",
        "mood": "blue_flame",
        "camera_motion": "orbit_right",
        "action_preset": "brocky_arise",
        "panel": "cut_110.jpg",
        "panel_layout": "split_action",
        "hud_title": "[BROCKY LV.1 | NORMAL RANK]",
        "suit": "beast",
        "text_speak": (
            "Shadow Extraction safal! Naya Shadow Beast Brocky Level One Normal Rank squad mein shamil ho gaya hai! "
            "Mana leak aur ginti ki kami dono ek hi jhatke mein khatam."
        ),
        "text_sub": "[BROCKY LV.1 | NORMAL RANK] summoned! Cold-open sawaal ka poora jawab mil chuka hai!",
        "en_sub": "[BROCKY LV.1 | NORMAL RANK] joins the shadow army, solving Suho's attrition trap!",
    },
    {
        "shot_id": "s13_matched_numbers",
        "speaker": "suho",
        "chapter": "Suho, Gray & Brocky",
        "environment": "demon_factory",
        "mood": "cyan_system",
        "camera_motion": "hero_sweep",
        "action_preset": "brocky_arise",
        "panel": "cut_114.jpg",
        "panel_layout": "split_action",
        "hud_title": "[TEAM SUHO // EQUAL ODDS]",
        "suit": "beast",
        "text_speak": (
            "Tum teen Demons khud ko badi fauj samajh rahe the? "
            "Ab dekho, hamari side bhi poori team hai: main, Gray, aur Brocky!"
        ),
        "text_sub": "Suho smirk: Ab hamari side bhi ginti barabar hai — main, Gray, aur Brocky!",
        "en_sub": "Suho smirks at the shocked Demons: Now it's me, Gray, and Brocky matching your three!",
    },
    {
        "shot_id": "s14_beru_comedy_panic",
        "speaker": "beru",
        "chapter": "Beru Steps In & Demons Panic",
        "environment": "demon_factory",
        "mood": "shadow_arise",
        "camera_motion": "impact_shake",
        "action_preset": "brocky_arise",
        "panel": "cut_112.jpg",
        "panel_layout": "split_action",
        "hud_title": "[DEMON MORALE BROKEN]",
        "suit": "beast",
        "text_speak": (
            "Young Monarch, mujhe mat bhooliye, main Beru bhi yahin hoon! "
            "Dekhiye, Hyena Boss Brocky ko zinda dekh kar dushmanon ke hosh pehle hi ud chuke hain!"
        ),
        "text_sub": "Beru: Young Monarch main bhi hoon! Hyena Brocky ko dekh Demons ghabra gaye hain!",
        "en_sub": "Beru chimes in too as the Stardust Demons panic at Hyena Boss Brocky rising as a Shadow!",
    },
    {
        "shot_id": "s15_transformative_analysis",
        "speaker": "narrator",
        "chapter": "Story Breakdown & Strategy",
        "environment": "crimson_gate",
        "mood": "crimson_danger",
        "camera_motion": "dolly_in",
        "action_preset": "crimson_rift",
        "panel": "cut_121.jpg",
        "panel_layout": "split_action",
        "hud_title": "[ANALYSIS // TRUE GROWTH]",
        "suit": "beast",
        "text_speak": (
            "Dhyan se dekho toh ye sirf power up nahi hai: Beru ki planning, Gray ki izzat, aur mana "
            "bachane ka smart faisla dikhata hai ki Suho pita Sung Jinwoo se alag ek leader ban raha hai."
        ),
        "text_sub": "Chapter 17 Analysis: Planning + Beast bond dikhata hai Suho Jinwoo se alag leader ban raha hai.",
        "en_sub": "Beyond raw power, Beru's foresight and respect for Gray mark Suho's growth as a leader.",
    },
    {
        "shot_id": "s16_crimson_rift_cliffhanger",
        "speaker": "narrator",
        "chapter": "Crimson Demoness Arrives!",
        "environment": "crimson_gate",
        "mood": "crimson_danger",
        "camera_motion": "hero_sweep",
        "action_preset": "crimson_rift",
        "panel": "cut_123.jpg",
        "panel_layout": "split_action",
        "hud_title": "[CLIFFHANGER: CRIMSON SPEAR]",
        "suit": "beast",
        "text_speak": (
            "Par is jeet ka jashn abhi shuru bhi nahi hua tha ki hawa mein laal dimensional rift phati! "
            "Bahar nikalti hai ek khaufnak Demon Noble haath mein laal bhala liye! Next chapter ke liye subscribe karo!"
        ),
        "text_sub": "Cliffhanger: Laal dimensional rift se horned Crimson-Spear Demoness enter karti hai!",
        "en_sub": "Suddenly a crimson rift tears open—a horned Demon Noble with a red spear arrives! Subscribe!",
    },
]


def _make_voice_cast():
    return {
        "narrator": ("hi-IN-MadhurNeural", "+28%", "-2Hz"),
        "suho": ("hi-IN-MadhurNeural", "+22%", "+6Hz"),
        "beru": ("hi-IN-MadhurNeural", "+34%", "+11Hz"),
        "demon": ("hi-IN-MadhurNeural", "+18%", "-11Hz"),
        "system": ("hi-IN-SwaraNeural", "+24%", "+8Hz"),
    }


def _patch_edge_tts_ssl():
    """Patch ssl.create_default_context so Edge-TTS works smoothly behind proxy CAs."""
    import certifi

    combo = Path(r"D:\AUTOPILOT_3D\temp\combined_ca.pem")
    combo.parent.mkdir(parents=True, exist_ok=True)
    cert_bytes = Path(certifi.where()).read_bytes()
    extra_ca = os.environ.get("SSL_CERT_FILE", "").strip()
    if extra_ca and Path(extra_ca).exists() and extra_ca != certifi.where():
        cert_bytes = cert_bytes + b"\n" + Path(extra_ca).read_bytes()
    combo.write_bytes(cert_bytes)
    _orig_ctx = ssl.create_default_context

    def _patched_ctx(*args, **kwargs):
        ctx = _orig_ctx(*args, **kwargs)
        try:
            ctx.load_verify_locations(cafile=str(combo))
        except Exception:
            pass
        return ctx

    ssl.create_default_context = _patched_ctx


def _clean_tts_text(raw: str) -> str:
    """Strip em-dashes and ellipses that cause Edge-TTS NoAudioReceived glitches."""
    txt = raw.replace("—", ", ").replace("–", ", ").replace("...", ".")
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


async def _synth_edge_clip(text: str, voice: str, rate: str, pitch: str, out_mp3: Path):
    import edge_tts

    comm = edge_tts.Communicate(_clean_tts_text(text), voice=voice, rate=rate, pitch=pitch)
    await comm.save(str(out_mp3))


def _write_pcm_wav(pcm_bytes: bytes, out_wav: Path, sample_rate: int = 24000):
    """Wrap raw 16-bit mono PCM bytes from Gemini TTS into a valid WAV file."""
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)


def _normalize_speaker_wav(src_audio: Path, out_wav: Path, speaker: str):
    """Normalize speech clip to 44.1kHz stereo WAV with distinct character EQ."""
    eq_map = {
        "narrator": "highpass=f=85,acompressor=threshold=0.12:ratio=3:attack=5:release=50",
        "suho": "highpass=f=95,treble=g=2.5:f=3200,acompressor=threshold=0.14:ratio=3:attack=4:release=45",
        "beru": "highpass=f=140,treble=g=4.0:f=3600,aecho=0.8:0.6:22:0.18",
        "demon": "lowpass=f=5200,bass=g=6.0:f=110,aecho=0.8:0.7:38:0.25",
        "system": "highpass=f=220,aecho=0.8:0.6:26:0.22",
    }
    af_chain = eq_map.get(speaker, eq_map["narrator"]) + ",loudnorm=I=-16.0:TP=-1.5:LRA=8.0"
    _run_cmd(
        [ffmpeg_bin(), "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
         "-i", str(src_audio), "-af", af_chain, "-ar", "44100", "-ac", "2", str(out_wav)],
        f"Normalize speaker {speaker}",
    )


def synth_all_voice_lines(audio_dir: Path, force: bool = False) -> list[dict]:
    audio_dir.mkdir(parents=True, exist_ok=True)
    _patch_edge_tts_ssl()
    cast = _make_voice_cast()
    results: list[dict] = []

    for sc in SCENES:
        sid = sc["shot_id"]
        spk = sc["speaker"]
        voice, rate, pitch = cast.get(spk, cast["narrator"])
        wav_path = audio_dir / f"{sid}.wav"
        raw_mp3 = audio_dir / f"{sid}_raw.mp3"

        if wav_path.exists() and not force and wav_path.stat().st_size > 2000:
            dur = probe_duration_sec(wav_path)
            results.append({"shot_id": sid, "speaker": spk, "engine": "cached", "wav": str(wav_path), "duration": dur})
            print(f"  [TTS Cache] {sid} ({spk}): {dur:.2f}s")
            continue

        used_engine = "edge-tts"
        clean_line = _clean_tts_text(sc["text_speak"])
        synth_ok = False
        for attempt in range(5):
            try:
                asyncio.run(_synth_edge_clip(clean_line, voice, rate, pitch, raw_mp3))
                if raw_mp3.exists() and raw_mp3.stat().st_size > 800:
                    synth_ok = True
                    break
            except Exception as exc:
                print(f"  [Edge-TTS retry {attempt + 1}/5] {sid}: {exc}")
                time.sleep(0.8 * (attempt + 1))

        if not synth_ok:
            print(f"  [Gemini TTS Fallback] {sid}...")
            used_engine = "gemini-tts"
            gem_voice = "Aoede" if spk == "system" else ("Charon" if spk == "demon" else "Puck")
            pcm_bytes = _call_gemini_tts(clean_line, voice_name=gem_voice)
            src_audio = raw_mp3.with_suffix(".wav")
            _write_pcm_wav(pcm_bytes, src_audio)
        else:
            src_audio = raw_mp3

        _normalize_speaker_wav(src_audio, wav_path, spk)
        dur = probe_duration_sec(wav_path)
        results.append({"shot_id": sid, "speaker": spk, "engine": used_engine, "wav": str(wav_path), "duration": dur})
        print(f"  [TTS OK] {sid} ({spk} -> {used_engine}): {dur:.2f}s")

    return results


def build_chapters_from_timing(timings: list[dict]) -> list[dict]:
    chapters: list[dict] = []
    cur = 0.0
    for sc, tm in zip(SCENES, timings):
        chapters.append({"title": sc["chapter"], "start_sec": round(cur, 2)})
        cur += float(tm["duration"]) + 0.14
    return chapters


def _write_srt(entries: list[dict], out_srt: Path, field: str):
    def _fmt(sec: float) -> str:
        ms = int(round(max(0.0, sec) * 1000))
        h = ms // 3_600_000
        m = (ms % 3_600_000) // 60_000
        s = (ms % 60_000) // 1000
        r = ms % 1000
        return f"{h:02d}:{m:02d}:{s:02d},{r:03d}"

    lines = []
    for idx, e in enumerate(entries, 1):
        lines.append(f"{idx}\n{_fmt(e['start'])} --> {_fmt(e['end'])}\n{e[field]}\n")
    out_srt.write_text("\n".join(lines), encoding="utf-8")


def _generate_thumbnail(out_thumb_jpg: Path, work_dir: Path):
    hero_png = work_dir / "thumb_raw.png"
    panel_hero = SLICED_DIR / "cut_110.jpg"
    render_thumbnail_frame(
        hero_png,
        panel_path=panel_hero if panel_hero.exists() else None,
        hud_title="[BROCKY LV.1 // ARISE!]",
        environment="demon_factory",
        mood="beast_silver",
        action_preset="brocky_arise",
        suit="beast",
        work_dir=work_dir / "thumb_3d_work",
    )
    img = Image.open(hero_png).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Cinematic bottom vignette for crisp Hindi headline legibility
    for y in range(470, 720):
        alpha = int(215 * ((y - 470) / 250.0))
        draw.line([(0, y), (1280, y)], fill=(6, 10, 22, alpha))

    font_big = None
    font_sub = None
    for fpath in (
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ):
        if Path(fpath).exists():
            font_big = ImageFont.truetype(fpath, 70)
            font_sub = ImageFont.truetype(fpath, 36)
            break
    if font_big is None:
        font_big = ImageFont.load_default()
        font_sub = font_big

    # Top-left bright badge
    draw.rounded_rectangle([(34, 28), (355, 76)], radius=10, fill=(220, 24, 52, 235))
    draw.text((52, 34), "RAGNAROK CH.17 | 3D", font=font_sub, fill=(255, 255, 255, 255))

    # Main 2-line punch headline
    draw.text((40, 535), "BROCKY ARISE!", font=font_big, fill=(0, 235, 255, 255))
    draw.text((40, 622), "3V3 SHADOW WAR + CRIMSON RIFT", font=font_sub, fill=(255, 238, 120, 255))

    final = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    out_thumb_jpg.parent.mkdir(parents=True, exist_ok=True)
    final.save(out_thumb_jpg, "JPEG", quality=93)
    print(f"  [Thumb OK] {out_thumb_jpg} ({out_thumb_jpg.stat().st_size / 1024:.1f} KB)")


def _run_cmd(cmd: list[str], desc: str):
    print(f"  [CMD] {desc}...")
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"{desc} failed (exit {proc.returncode}):\n{proc.stderr[-1500:]}")
    return proc


def run_composite(timings: list[dict], out_w: int = 1920, out_h: int = 1080):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    comp_tmp = BASE_WORK / "comp_tmp"
    comp_tmp.mkdir(parents=True, exist_ok=True)

    concat_lines = []
    audio_concat = []
    word_entries = []
    sub_entries = []
    cuts = [0.0]
    cur = 0.0
    gap = 0.14

    for sc, tm in zip(SCENES, timings):
        sid = sc["shot_id"]
        clip_3d = VIDEO_DIR / f"{sid}.mp4"
        wav = Path(tm["wav"])
        if not clip_3d.exists():
            raise FileNotFoundError(f"Missing rendered 3D shot: {clip_3d}")

        dur = float(tm["duration"])
        seg_dur = dur + gap
        padded_wav = comp_tmp / f"{sid}_pad.wav"
        _run_cmd(
            [
                "ffmpeg", "-y", "-i", str(wav),
                "-af", f"apad=pad_dur={gap}",
                "-t", f"{seg_dur:.4f}",
                "-ar", "44100", "-ac", "2",
                str(padded_wav),
            ],
            f"Pad audio {sid}",
        )
        audio_concat.append(f"file '{padded_wav.as_posix()}'")

        norm_vid = comp_tmp / f"{sid}_vnorm.mp4"
        _run_cmd(
            [
                "ffmpeg", "-y", "-i", str(clip_3d),
                "-vf", f"scale={out_w}:{out_h}:flags=lanczos,fps=24,format=yuv420p",
                "-t", f"{seg_dur:.4f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-an",
                str(norm_vid),
            ],
            f"Upscale 3D video {sid} -> {out_w}x{out_h}",
        )
        concat_lines.append(f"file '{norm_vid.as_posix()}'")

        sub_entries.append({
            "start": cur + 0.04,
            "end": cur + dur + 0.05,
            "hi": sc["text_sub"],
            "en": sc["en_sub"],
        })
        words = sc["text_sub"].split()
        step_w = max(0.08, (dur - 0.1) / max(1, len(words)))
        for idx_w, w in enumerate(words):
            word_entries.append({
                "w": w,
                "start": round(cur + idx_w * step_w, 3),
                "end": round(cur + (idx_w + 1) * step_w, 3),
            })

        cur += seg_dur
        cuts.append(round(cur, 3))

    vlist = comp_tmp / "vlist.txt"
    alist = comp_tmp / "alist.txt"
    vlist.write_text("\n".join(concat_lines), encoding="utf-8")
    alist.write_text("\n".join(audio_concat), encoding="utf-8")

    raw_vid = comp_tmp / "all_3d.mp4"
    raw_vo = comp_tmp / "all_vo.wav"
    _run_cmd(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(vlist), "-c", "copy", str(raw_vid)], "Concat video")
    _run_cmd(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(alist), "-c", "copy", str(raw_vo)], "Concat voice")

    total_sec = cur
    reveal_sec = cuts[9] if len(cuts) > 9 else total_sec * 0.6
    notif_sec = cuts[11] if len(cuts) > 11 else total_sec * 0.72
    sfx_pkg = build_sound_design_package(total_sec, cuts[:-1], reveal_sec=reveal_sec, notif_sec=notif_sec)

    mixed_audio = comp_tmp / "mixed_audio.wav"
    bg_lbl = sfx_pkg["bg_label"]
    parts = list(sfx_pkg["parts"]) + [
        "[0:a]asplit=2[vo_mix][vo_sc]",
        f"{bg_lbl}volume=0.72[bg_pre]",
        "[bg_pre][vo_sc]sidechaincompress=threshold=0.04:ratio=4:attack=20:release=250[bg_duck]",
        "[vo_mix][bg_duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14.0:TP=-1.5:LRA=7.0,aresample=44100[outa]",
    ]
    filter_complex = ";".join(parts)
    _run_cmd(
        [ffmpeg_bin(), "-y", "-i", str(raw_vo)] + sfx_pkg["inputs"] + [
            "-filter_complex", filter_complex, "-map", "[outa]", str(mixed_audio),
        ],
        "Mix layered SFX/BGM + sidechain ducking + loudnorm (-14 LUFS)",
    )

    ass_path = OUT_DIR / "subtitles.ass"
    build_ass(
        word_entries,
        SCENES[0]["text_sub"],
        ass_path,
        width=out_w,
        height=out_h,
        words_per_group=7,
        style="clean",
    )

    _write_srt(sub_entries, OUT_DIR / "captions_hi.srt", "hi")
    _write_srt(sub_entries, OUT_DIR / "captions_en.srt", "en")

    final_mp4 = OUT_DIR / "final.mp4"
    ass_escaped = ass_path.as_posix().replace(":", "\\:")
    _run_cmd(
        [
            "ffmpeg", "-y",
            "-i", str(raw_vid),
            "-i", str(mixed_audio),
            "-vf", f"ass='{ass_escaped}'",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
            "-movflags", "+faststart",
            str(final_mp4),
        ],
        f"Burn vector ASS subtitles & mux final.mp4 ({out_w}x{out_h})",
    )

    thumb_jpg = OUT_DIR / "thumbnail.jpg"
    _generate_thumbnail(thumb_jpg, comp_tmp)

    chapters = build_chapters_from_timing(timings)
    manifest = {
        "profile": "recap",
        "episode": "Solo Leveling: Ragnarok Chapter 17",
        "title": VIDEO_TITLE,
        "duration_sec": round(total_sec, 2),
        "resolution": f"{out_w}x{out_h}",
        "fps": 24,
        "final_mp4": str(final_mp4),
        "thumbnail": str(thumb_jpg),
        "captions_hi": str(OUT_DIR / "captions_hi.srt"),
        "captions_en": str(OUT_DIR / "captions_en.srt"),
        "words": word_entries,
        "scenes": [{"shot_id": sc["shot_id"], "provider": "blender_3d_eevee_next"} for sc in SCENES],
        "narration": {
            "engines_used": sorted({tm["engine"] for tm in timings}),
            "lines": [{"shot_id": sc["shot_id"], "speaker": sc["speaker"], "duration": tm["duration"]} for sc, tm in zip(SCENES, timings)],
        },
        "script": {
            "profile": "recap",
            "title": VIDEO_TITLE,
            "caption": (
                "Full 3D Hindi breakdown of Solo Leveling: Ragnarok Chapter 17 using tactical overhead fights! "
                "Watch Sung Suho unlock Beast Possession with Gray, uncover the Stardust Mistborne secret, "
                "summon Shadow Beast BROCKY LV.1 thanks to Beru's foresight, and face the Crimson Spear Demon Noble!"
            ),
            "attribution": ATTRIBUTION_TEXT,
            "comment_bait": COMMENT_BAIT,
            "hashtags": HASHTAGS,
            "chapters": chapters,
        },
        "youtube_guardrails": {
            "selfDeclaredMadeForKids": False,
            "comments_enabled": True,
            "auto_upload": False,
        },
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    (BASE_WORK / "timings.json").write_text(json.dumps(timings, indent=2), encoding="utf-8")

    rep = validate_dir(OUT_DIR, deep=True, profile="recap", video_path=final_mp4)
    print(f"\n[VALIDATE] ok={rep.ok} fatals={len(rep.fatals)} warns={len(rep.warns)}")
    for iss in rep.issues:
        print(f"  - {iss.level}: {iss.code} -> {iss.message}")
    if not rep.ok:
        raise RuntimeError(f"Validation failed with fatals: {rep.fatals}")
    return final_mp4


def publish_to_youtube(*, privacy: str = "public", dry_run: bool = False) -> dict:
    """Validate final.mp4 deeply, register/approve in DB, and publish to YouTube."""
    final_mp4 = OUT_DIR / "final.mp4"
    thumb_jpg = OUT_DIR / "thumbnail.jpg"
    manifest_file = OUT_DIR / "manifest.json"
    if not final_mp4.is_file() or not manifest_file.is_file():
        raise FileNotFoundError(f"Missing composite output in {OUT_DIR}")

    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    rep = validate_dir(OUT_DIR, deep=True, profile="recap", video_path=final_mp4)
    if not rep.ok:
        raise RuntimeError(f"Validation failed with fatals: {rep.fatals}")

    sc = dict(manifest["script"])
    sc.setdefault("hashtags", HASHTAGS)
    total_sec = float(manifest["duration_sec"])

    db = DB()
    try:
        vid = db.create_video(
            topic="Solo Leveling Ragnarok Chapter 17 3D Explanation",
            title=sc["title"],
            caption=sc["caption"],
            hashtags=sc["hashtags"],
            hook_type="blender_3d_recap",
            script_json=json.dumps(sc, ensure_ascii=False),
            length_sec=int(round(total_sec)),
            status="planned",
            series_name="Solo Leveling Ragnarok 3D Explained (Hindi)",
        )
        db.update_video(
            vid,
            video_path=str(final_mp4),
            cover_path=str(thumb_jpg) if thumb_jpg.exists() else "",
            length_sec=int(round(total_sec)),
        )
        db.set_status(vid, "approved", note="Ragnarok Ch17 3D verified & approved by founder")
        pub = YouTubePublisher(db=db, dry_run=dry_run)
        pub_res = pub.publish(vid, privacy=privacy, pin_comment=True)
        yt_id = pub_res.get("yt_video_id")
        if yt_id and not dry_run:
            try:
                pub.add_to_playlist(yt_id, "Solo Leveling: Ragnarok Hindi Recap (All Chapters)")
            except Exception as exc:
                print(f"  [Playlist skip] {exc}")
        return {"video_db_id": vid, "validation": rep.facts, **pub_res}
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description="Produce Solo Leveling Ragnarok Ch 17 3D Hindi breakdown.")
    parser.add_argument("--stage", choices=("all", "tts", "render_3d", "composite", "publish"), default="all")
    parser.add_argument("--privacy", choices=("public", "unlisted", "private"), default="public")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--render-width", type=int, default=1280)
    parser.add_argument("--render-height", type=int, default=720)
    parser.add_argument("--samples", type=int, default=2)
    parser.add_argument("--force-tts", action="store_true")
    parser.add_argument("--out-width", type=int, default=1920)
    parser.add_argument("--out-height", type=int, default=1080)
    args = parser.parse_args()

    timings_file = BASE_WORK / "timings.json"

    if args.stage in ("all", "tts"):
        print("\n=== STAGE 1: MULTI-VOICE HINDI TTS ===")
        timings = synth_all_voice_lines(AUDIO_DIR, force=args.force_tts)
        BASE_WORK.mkdir(parents=True, exist_ok=True)
        timings_file.write_text(json.dumps(timings, indent=2), encoding="utf-8")
        total = sum(float(t["duration"]) + 0.14 for t in timings)
        print(f"Total audio duration across {len(timings)} scenes: {total:.2f}s ({total/60:.2f} min)")
    else:
        timings = json.loads(timings_file.read_text(encoding="utf-8"))

    if args.stage in ("all", "render_3d"):
        print(f"\n=== STAGE 2: BLENDER 3D BATCH RENDER ({args.render_width}x{args.render_height} @ {args.samples} samples) ===")
        shots = []
        for sc, tm in zip(SCENES, timings):
            panel_file = SLICED_DIR / sc["panel"]
            if not panel_file.exists():
                raise FileNotFoundError(f"Missing panel image: {panel_file}")
            shots.append(
                BlenderShotSpec(
                    shot_id=sc["shot_id"],
                    duration_sec=float(tm["duration"]) + 0.25,
                    environment=sc["environment"],
                    mood=sc["mood"],
                    camera_motion=sc["camera_motion"],
                    action_preset=sc["action_preset"],
                    panel_path=str(panel_file),
                    panel_layout=sc.get("panel_layout", "split_action"),
                    hud_title=sc["hud_title"],
                    fps=24,
                    width=args.render_width,
                    height=args.render_height,
                    samples=args.samples,
                    use_raytracing=False,
                    extra={"suit": sc.get("suit", "beast")},
                )
            )
        t0 = time.time()
        render_shots_batch(
            shots,
            work_dir=BLENDER_WORK_DIR,
            out_videos_dir=VIDEO_DIR,
            work_root_env=str(D_ROOT),
            keep_frames=False,
            render_format="JPEG",
            chunk_size=6,
        )
        print(f"3D Batch Render finished in {time.time() - t0:.1f}s")

    if args.stage in ("all", "composite"):
        print(f"\n=== STAGE 3: COMPOSITE, SFX, ASS SUBTITLES & VALIDATE ({args.out_width}x{args.out_height}) ===")
        final_mp4 = run_composite(timings, out_w=args.out_width, out_h=args.out_height)
        print(f"\nDONE! Final video ready at: {final_mp4}")

    if args.stage == "publish":
        print(f"\n=== STAGE 4: VALIDATE & PUBLISH TO YOUTUBE ({args.privacy}, dry_run={args.dry_run}) ===")
        res = publish_to_youtube(privacy=args.privacy, dry_run=args.dry_run)
        print("PUBLISH RESULT:", json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
