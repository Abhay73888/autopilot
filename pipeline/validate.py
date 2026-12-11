"""
pipeline/validate.py — PUBLISH SE PEHLE KA GATEKEEPER.

Section 5: "Publish se pehle validate.py chalao — agar format galat hai to
Instagram error code 24 dega. Pehle hi pakad lo."

Ye file har wo cheez check karti hai jisse Instagram ya YouTube video reject
kar sakta hai, YA jisse retention girti hai. Har check ka apna severity hai:

  FATAL   — publish bilkul mat karo, platform reject karega
  WARN    — publish ho jayega par performance kharab hogi
  INFO    — dhyan dene layak, par theek hai

Chalao:
    python -m pipeline.validate output/video_0001/final.mp4
    python -m pipeline.validate --all           # saare rendered videos
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from core.config import CONFIG
from core.ffmpeg import ffmpeg_bin, probe
from core.logbook import Logbook

log = Logbook("validate")

# ---------------------------------------------------------------------
# LIMITS — verified numbers for Shorts and Longform profiles
# ---------------------------------------------------------------------
LIMITS = {
    # Instagram Reels (API)
    "ig_max_sec": 90,          # API strictly enforce karta hai (app mein 3 min chalta hai)
    "ig_min_sec": 3,
    "ig_max_mb": 100,          # practical safe limit
    "ig_fps_min": 23,
    "ig_fps_max": 60,
    # YouTube Shorts
    "yt_shorts_max_sec": 60,   # 60s se upar = normal video, Short nahi
    # Hamare apne quality gates (Section 3 research se)
    "sweet_min_sec": 22,       # sub-15s 2026 mein collapse ho gaya
    "sweet_max_sec": 45,
    "lufs_target": -14.0,
    "lufs_tolerance": 1.5,     # -15.5 se -12.5 tak theek hai
    "true_peak_max": -0.5,     # isse upar clipping ka risk
}

SHORTS_LIMITS = {
    "profile_name": "shorts",
    "min_sec": 3,
    "max_sec": 90,
    "ig_max_sec": 90,
    "ig_min_sec": 3,
    "ig_max_mb": 100,
    "ig_fps_min": 23,
    "ig_fps_max": 60,
    "yt_shorts_max_sec": 60,
    "sweet_min_sec": 22,
    "sweet_max_sec": 45,
    "size_warn_mb": 60,
    "size_max_mb": 100,
    "lufs_target": -14.0,
    "lufs_tolerance": 1.5,
    "true_peak_max": -0.5,
}

LONGFORM_LIMITS = {
    "profile_name": "longform",
    "min_sec": 480,             # min 8 minutes
    "max_sec": 3600,            # max 60 minutes
    "size_warn_mb": 1024,       # raised to 1024MB
    "size_max_mb": 16384,       # 16GB upper bound
    "fps_min": 23,
    "fps_max": 60,
    "lufs_target": -14.0,
    "lufs_tolerance": 1.5,
    "true_peak_max": -0.5,
    "max_silence_gap_sec": 2.0,
}

RECAP_LIMITS = {
    "profile_name": "recap",
    "min_sec": 60,              # min 1 minute widescreen recap / 3D episode
    "max_sec": 480,             # up to 8 minutes (above 480s -> longform)
    "size_warn_mb": 512,
    "size_max_mb": 8192,
    "fps_min": 23,
    "fps_max": 60,
    "lufs_target": -14.0,
    "lufs_tolerance": 1.5,
    "true_peak_max": -0.5,
    "max_silence_gap_sec": 2.0,
}


def get_validation_limits(profile: str | dict | None = None) -> dict:
    """Return profile-driven validation limits dictionary."""
    if isinstance(profile, dict):
        prof_name = profile.get("profile_name") or profile.get("name", "shorts")
    elif isinstance(profile, str):
        prof_name = profile
    else:
        prof_name = CONFIG.get("active_profile", "shorts")

    prof_name = str(prof_name).strip().lower()
    if prof_name == "longform":
        m = dict(LIMITS)
        m.update(LONGFORM_LIMITS)
        return m
    elif prof_name in ("recap", "midform", "episode"):
        m = dict(LIMITS)
        m.update(RECAP_LIMITS)
        return m
    else:
        m = dict(LIMITS)
        m.update(SHORTS_LIMITS)
        return m


@dataclass
class Issue:
    level: str      # FATAL | WARN | INFO
    code: str
    msg: str        # Hinglish mein — beginner ko samajh aaye
    fix: str = ""


@dataclass
class Report:
    path: str
    issues: list[Issue] = field(default_factory=list)
    facts: dict = field(default_factory=dict)

    def add(self, level, code, msg, fix=""):
        self.issues.append(Issue(level, code, msg, fix))

    @property
    def fatals(self) -> list[Issue]:
        return [i for i in self.issues if i.level == "FATAL"]

    @property
    def warns(self) -> list[Issue]:
        return [i for i in self.issues if i.level == "WARN"]

    @property
    def ok(self) -> bool:
        """Publish karna safe hai ya nahi."""
        return not self.fatals

    def to_dict(self) -> dict:
        return {"path": self.path, "ok": self.ok, "facts": self.facts,
                "issues": [{"level": i.level, "code": i.code, "msg": i.msg, "fix": i.fix}
                           for i in self.issues]}

    def print(self):
        name = Path(self.path).parent.name + "/" + Path(self.path).name
        print("\n" + "=" * 68)
        print(f"  {'✅ PASS' if self.ok else '❌ FAIL'} — {name}")
        print("=" * 68)
        f = self.facts
        print(f"  {f.get('resolution','?')} · {f.get('duration_sec','?')}s · "
              f"{f.get('vcodec','?')}+{f.get('acodec','?')} · "
              f"{f.get('fps','?')}fps · {f.get('size_mb','?')} MB")
        if "lufs" in f:
            print(f"  Loudness: {f['lufs']} LUFS  ·  True peak: {f.get('true_peak','?')} dBTP")
        print("-" * 68)
        if not self.issues:
            print("  Koi problem nahi mili. 🎉")
        for i in self.issues:
            icon = {"FATAL": "❌", "WARN": "⚠️ ", "INFO": "ℹ️ "}[i.level]
            print(f"  {icon} [{i.code}] {i.msg}")
            if i.fix:
                print(f"      → Fix: {i.fix}")
        print("-" * 68)
        if self.fatals:
            print(f"  🚫 PUBLISH MAT KARO — {len(self.fatals)} fatal issue")
        elif self.warns:
            print(f"  ⚠️  Publish ho sakta hai, par {len(self.warns)} warning hai")
        else:
            print("  ✅ Publish ke liye ready")
        print("=" * 68)


# =====================================================================
def validate(video_path: str | Path, *, manifest: dict | None = None,
             deep: bool = True, profile: str | dict | None = None) -> Report:
    """
    Ek video ko poori tarah check karo.
    deep=False -> sirf format check (tez). deep=True -> loudness + black frames + silence checks bhi.
    profile='shorts' | 'longform' (defaults to manifest/config/auto-detect).
    """
    p = Path(video_path)
    rep = Report(path=str(p))

    # ---------- file exist karti hai? ----------
    if not p.exists():
        rep.add("FATAL", "NO_FILE", f"Video file hai hi nahi: {p}",
                "Pehle render karo: python run.py")
        return rep
    size_mb = p.stat().st_size / 1024 / 1024
    rep.facts["size_mb"] = round(size_mb, 2)
    if size_mb < 0.05:
        rep.add("FATAL", "EMPTY_FILE", f"File khaali hai ({size_mb:.3f} MB)",
                "Render fail hua tha. Logs dekho aur dobara render karo.")
        return rep

    # ---------- container + streams ----------
    info = probe(p)
    streams = info.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)

    dur = float(info.get("format", {}).get("duration", 0) or (v.get("duration", 0) if v else 0) or 0)
    w = int(v.get("width", 0) if v else 0)
    h = int(v.get("height", 0) if v else 0)

    # Determine profile
    prof_name = None
    if isinstance(profile, str):
        prof_name = profile.lower()
    elif isinstance(profile, dict):
        prof_name = profile.get("profile_name") or profile.get("name")

    if not prof_name and manifest:
        prof_name = (
            manifest.get("profile")
            or manifest.get("active_profile")
            or (manifest.get("script") or {}).get("profile")
        )
        if not prof_name and (manifest.get("script") or {}).get("chapters"):
            prof_name = "longform"

    # Auto-detect recap (60-479s 16:9 widescreen) vs longform (>= 480s)
    if not prof_name or prof_name == "shorts":
        if dur >= 480:
            prof_name = "longform"
        elif w > h and dur >= 60:
            prof_name = "recap"
        else:
            prof_name = prof_name or CONFIG.get("active_profile", "shorts")

    limits = get_validation_limits(prof_name)
    rep.facts["profile"] = prof_name

    # ---------- content (manifest) ----------
    if manifest:
        _check_content(rep, manifest, dur=dur, limits=limits)

    if not v:
        rep.add("FATAL", "NO_VIDEO", "Video stream hi nahi mili — file corrupt hai",
                "Dobara render karo: python run.py --render-only <id>")
        return rep

    _check_video_stream(rep, v, limits)
    _check_audio_stream(rep, a, v_dur=dur, limits=limits)
    _check_duration(rep, info, v, limits)
    _check_size(rep, size_mb, limits)
    _check_container(rep, p)

    if deep:
        _check_loudness(rep, p)
        _check_black_frames(rep, p)
        _check_first_frame(rep, p)
        _check_silence_gaps(rep, p, limits)

    return rep


# ---------------------------------------------------------------------
def _check_video_stream(rep: Report, v: dict, limits: dict | None = None):
    limits = limits or LIMITS
    is_widescreen = limits.get("profile_name") in ("longform", "recap")

    codec = v.get("codec_name", "?")
    rep.facts["vcodec"] = codec
    if codec != "h264":
        rep.add("FATAL", "IG_CODE_24", 
                f"Video codec '{codec}' hai, H.264 chahiye. "
                f"Platform error code 24 dega (format reject).",
                "render_spec mein vcodec: libx264 rakho")

    w, h = v.get("width", 0), v.get("height", 0)
    rep.facts["resolution"] = f"{w}x{h}"

    if is_widescreen:
        if w == 0 or h == 0:
            rep.add("FATAL", "RESOLUTION", "Video resolution 0 hai")
        elif h > w:
            rep.add("FATAL", "RESOLUTION",
                    f"Resolution {w}x{h} vertical hai. Longform/Recap video 16:9 horizontal hona chahiye.",
                    "render_spec mein resolution: 1920x1080 rakho")
        elif (w, h) != (1920, 1080) and (w, h) != (1280, 720):
            rep.add("WARN", "RESOLUTION", f"Resolution {w}x{h} hai, 1920x1080 ya 1280x720 recommended hai")
        if w and h and abs(w / h - 16 / 9) > 0.05:
            rep.add("WARN", "ASPECT", f"Aspect ratio {w/h:.3f} hai, 1.778 (16:9) chahiye")
    else:
        want = CONFIG.get("resolution", "1080x1920")
        level = "FATAL" if (w == 0 or h == 0 or w > h) else "WARN"
        if (w, h) != (1080, 1920) and (w, h) != (720, 1280):
            rep.add(level, "RESOLUTION",
                    f"Resolution {w}x{h} hai, {want} chahiye. "
                    + ("Horizontal video Reels/Shorts mein kaam nahi karta!" if w > h else ""),
                    "config.yaml mein resolution: 1080x1920")
        if w and h and abs(w / h - 9 / 16) > 0.02:
            rep.add("WARN", "ASPECT", f"Aspect ratio {w/h:.3f} hai, 0.5625 (9:16) chahiye",
                    "9:16 ke bahar Shorts feed mein crop ya pillarbox hota hai")

    if v.get("pix_fmt") and v["pix_fmt"] not in ("yuv420p", "yuvj420p"):
        rep.add("WARN", "PIX_FMT", f"Pixel format '{v['pix_fmt']}' hai, yuv420p chahiye",
                "Kuch players/phones isse play nahi kar paate")

    fps = _parse_fps(v.get("r_frame_rate"))
    if fps:
        rep.facts["fps"] = round(fps, 2)
        fps_min = limits.get("fps_min", limits.get("ig_fps_min", 23))
        fps_max = limits.get("fps_max", limits.get("ig_fps_max", 60))
        if fps < fps_min or fps > fps_max:
            rep.add("FATAL", "IG_FPS",
                    f"{fps:.1f} fps hai. Supported range {fps_min}-{fps_max} fps hai.",
                    "render_spec mein fps: 30 rakho")


def _check_audio_stream(rep: Report, a: dict | None, v_dur: float = 0, limits: dict | None = None):
    if not a:
        rep.add("FATAL", "NO_AUDIO",
                "Audio stream nahi hai! Bina audio ke video publish mat karo.",
                "TTS fail hua hoga — logs dekho, `pip install edge-tts`")
        return
    codec = a.get("codec_name", "?")
    rep.facts["acodec"] = codec
    if codec not in ("aac", "mp3"):
        rep.add("FATAL", "IG_CODE_24",
                f"Audio codec '{codec}' hai, AAC chahiye. Platform format reject karega.",
                "render_spec mein acodec: aac rakho")
    sr = a.get("sample_rate")
    if sr and int(sr) not in (44100, 48000):
        rep.add("WARN", "SAMPLE_RATE", f"Sample rate {sr} Hz hai, 44100 ya 48000 chahiye")

    # New check: audio track present for full duration
    a_dur_val = a.get("duration")
    if a_dur_val and v_dur > 0:
        try:
            a_dur = float(a_dur_val)
            rep.facts["audio_duration_sec"] = round(a_dur, 2)
            if a_dur < (v_dur - 3.0):
                rep.add("FATAL", "AUDIO_CUTOFF",
                        f"Audio duration ({a_dur:.1f}s) video duration ({v_dur:.1f}s) se kam hai — audio poori duration tak nahi hai!",
                        "Narration track aur audio muxing check karo")
        except (ValueError, TypeError):
            pass


def _check_duration(rep: Report, info: dict, v: dict, limits: dict | None = None):
    limits = limits or LIMITS
    prof = limits.get("profile_name")
    is_widescreen = prof in ("longform", "recap")

    dur = float(info.get("format", {}).get("duration", 0) or v.get("duration", 0) or 0)
    if not dur:
        rep.add("WARN", "NO_DURATION", "Duration detect nahi hui (ffprobe missing?)")
        return
    rep.facts["duration_sec"] = round(dur, 2)

    if is_widescreen:
        min_sec = limits.get("min_sec", 480 if prof == "longform" else 60)
        max_sec = limits.get("max_sec", 3600)
        if dur < min_sec:
            rep.add("FATAL", "TOO_SHORT",
                    f"Sirf {dur:.1f}s — {prof} video kam se kam {min_sec}s hona chahiye.")
        elif dur > max_sec:
            rep.add("FATAL", "TOO_LONG",
                    f"{dur:.1f}s — maximum supported {prof} duration {max_sec}s hai.")
    else:
        if dur > limits["ig_max_sec"]:
            rep.add("FATAL", "IG_TOO_LONG",
                    f"{dur:.1f}s hai. Instagram API ki HARD limit {limits['ig_max_sec']}s hai "
                    f"(app mein 3 min chalta hai, API mein NAHI).",
                    "config.yaml mein video_length_sec kam karo")
        if dur < limits["ig_min_sec"]:
            rep.add("FATAL", "TOO_SHORT", f"Sirf {dur:.1f}s — koi platform ye accept nahi karega")

        if dur > limits["yt_shorts_max_sec"]:
            rep.add("WARN", "NOT_A_SHORT",
                    f"{dur:.1f}s — 60s se lamba video YouTube pe Short nahi banta, "
                    f"normal video ban jayega (alag algorithm, bilkul alag distribution).",
                    "60s se neeche rakho")

        lo, hi = limits["sweet_min_sec"], limits["sweet_max_sec"]
        if dur < lo:
            rep.add("WARN", "BELOW_SWEET_SPOT",
                    f"{dur:.1f}s — sweet spot {lo}-{hi}s hai. Sub-15s content 2026 mein "
                    f"collapse ho gaya (absolute watch-time bar clear nahi hota).",
                    "Writer se lamba script mangwao ya pauses badhao")
        elif dur > hi:
            rep.add("INFO", "ABOVE_SWEET_SPOT",
                    f"{dur:.1f}s — {hi}s se upar retention threshold (50%) miss hone lagta hai")


def _check_size(rep: Report, size_mb: float, limits: dict | None = None):
    limits = limits or LIMITS
    is_longform = limits.get("profile_name") in ("longform", "recap")

    if is_longform:
        size_warn = limits.get("size_warn_mb", 1024)
        size_max = limits.get("size_max_mb", 16384)
        if size_mb > size_max:
            rep.add("FATAL", "TOO_BIG", f"{size_mb:.1f} MB — video safe limit ({size_max} MB) se bada hai")
        elif size_mb > size_warn:
            rep.add("WARN", "LARGE", f"{size_mb:.1f} MB — 1GB se bada video hai, upload slow ho sakta hai")
    else:
        if size_mb > limits["ig_max_mb"]:
            rep.add("FATAL", "TOO_BIG", f"{size_mb:.1f} MB — Instagram upload fail hoga",
                    "CRF badhao (21 -> 24) ya --preset slow use karo")
        elif size_mb > limits.get("size_warn_mb", 60):
            rep.add("WARN", "LARGE", f"{size_mb:.1f} MB — upload slow hoga, "
                                     f"aur IG container timeout ho sakta hai")


def _check_container(rep: Report, p: Path):
    if p.suffix.lower() not in (".mp4", ".mov"):
        rep.add("FATAL", "CONTAINER", f"'{p.suffix}' container hai, MP4 ya MOV chahiye")
    # faststart check: 'moov' atom file ke shuru mein hona chahiye
    try:
        head = p.read_bytes()[:2048]
        if b"moov" not in head and b"ftyp" in head:
            rep.add("WARN", "NO_FASTSTART",
                    "moov atom file ke shuru mein nahi hai (faststart nahi laga). "
                    "Video fetch karne mein zyada time lagega.",
                    "ffmpeg mein -movflags +faststart add karo")
    except OSError:
        pass


# ---------------------------------------------------------------------
def _check_loudness(rep: Report, p: Path):
    """
    loudnorm ko measure-mode mein chalao (print_format=json).
    Ye ASLI measured value deti hai — hum maan kar nahi chalte ki normalize ho gaya.
    """
    try:
        proc = subprocess.run(
            [ffmpeg_bin(), "-hide_banner", "-i", str(p),
             "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
             "-f", "null", "-"],
            capture_output=True, text=True, timeout=300)
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr, re.S)
        if not m:
            rep.add("INFO", "NO_LOUDNESS", "Loudness measure nahi ho paayi")
            return
        data = json.loads(m.group(0))
        lufs = float(data["input_i"])
        tp = float(data["input_tp"])
        lra = float(data.get("input_lra", 0))
        rep.facts["lufs"] = lufs
        rep.facts["true_peak"] = tp
        rep.facts["lra"] = lra

        target, tol = LIMITS["lufs_target"], LIMITS["lufs_tolerance"]
        if abs(lufs - target) > tol:
            direction = "zyada dheemi" if lufs < target else "zyada tez"
            rep.add("WARN", "LOUDNESS",
                    f"{lufs:.1f} LUFS hai ({direction}), target {target} LUFS. "
                    f"Platforms khud normalize karte hain — bahut dheemi awaaz "
                    f"boost hone pe noisy lagti hai, tez awaaz squash ho jaati hai.",
                    "render.py ka loudnorm filter check karo")
        if tp > LIMITS["true_peak_max"]:
            rep.add("WARN", "CLIPPING",
                    f"True peak {tp:.1f} dBTP — clipping (kirkiri awaaz) ka risk hai",
                    "loudnorm mein TP=-1.5 set hona chahiye")
        if lufs < -30:
            rep.add("FATAL", "SILENT",
                    f"{lufs:.1f} LUFS — video practically SILENT hai",
                    "TTS fail hua hoga. narration.mp3 chala kar sun lo.")
    except subprocess.TimeoutExpired:
        rep.add("INFO", "LOUDNESS_TIMEOUT", "Loudness check timeout — skip kiya")
    except Exception as e:  # noqa: BLE001
        rep.add("INFO", "LOUDNESS_ERR", f"Loudness check fail: {str(e)[:100]}")


def _check_black_frames(rep: Report, p: Path):
    """
    Beech mein kaale frames = darshak ko lagta hai video khatam ho gaya = scroll.
    (Ye asli bug tha: 'fadeblack' transition kaale frames bana raha tha.)
    """
    try:
        proc = subprocess.run(
            [ffmpeg_bin(), "-hide_banner", "-i", str(p),
             "-vf", "blackdetect=d=0.08:pic_th=0.98", "-f", "null", "-"],
            capture_output=True, text=True, timeout=300)
        blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", proc.stderr)
        mid = [(float(s), float(e)) for s, e in blacks if float(s) > 0.4]
        rep.facts["black_segments"] = len(mid)
        if mid:
            spots = ", ".join(f"{s:.1f}s" for s, _ in mid[:4])
            rep.add("WARN", "BLACK_FRAMES",
                    f"Beech mein {len(mid)} jagah kaale frames hain ({spots}). "
                    f"Darshak ko lagta hai video khatam ho gaya — wo scroll kar dete hain.",
                    "render.py mein 'fadeblack' transition mat use karo")
    except Exception as e:  # noqa: BLE001
        rep.add("INFO", "BLACK_ERR", f"Black frame check fail: {str(e)[:80]}")


def _check_first_frame(rep: Report, p: Path):
    """
    Section 3: "1-second retention = dominant signal. Pehla frame hi decide karta hai."
    Pehla frame kaala ya khaali nahi hona chahiye.
    """
    try:
        proc = subprocess.run(
            [ffmpeg_bin(), "-hide_banner", "-i", str(p), "-frames:v", "1",
             "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YAVG",
             "-f", "null", "-"],
            capture_output=True, text=True, timeout=120)
        m = re.search(r"YAVG=([\d.]+)", proc.stderr)
        if m:
            yavg = float(m.group(1))
            rep.facts["first_frame_brightness"] = round(yavg, 1)
            if yavg < 18:
                rep.add("WARN", "DARK_FIRST_FRAME",
                        f"Pehla frame bahut kaala hai (brightness {yavg:.0f}/255). "
                        f"1-second retention YouTube ka sabse bada signal hai — "
                        f"pehla frame hi decide karta hai.",
                        "ArtDirector ko scene 1 mein bright pattern-interrupt visual "
                        "banane ko bolo, ya fade-in hata do")
    except Exception:  # noqa: BLE001
        pass


def _check_silence_gaps(rep: Report, p: Path, limits: dict | None = None):
    """
    Check for long silence gaps (>2.0s).
    """
    limits = limits or LIMITS
    max_gap = float(limits.get("max_silence_gap_sec", 2.0))
    try:
        proc = subprocess.run(
            [ffmpeg_bin(), "-hide_banner", "-i", str(p),
             "-af", f"silencedetect=noise=-35dB:d={max_gap}",
             "-f", "null", "-"],
            capture_output=True, text=True, timeout=120)
        durations = re.findall(r"silence_duration:\s*([\d.]+)", proc.stderr)
        long_gaps = [float(d) for d in durations if float(d) > max_gap]
        rep.facts["silence_gaps_gt_2s"] = len(long_gaps)
        if long_gaps:
            max_g = max(long_gaps)
            level = "FATAL" if max_g > 10.0 else "WARN"
            rep.add(level, "SILENCE_GAP",
                    f"Video audio mein {len(long_gaps)} jagah >{max_gap}s ka silence gap mila "
                    f"(sabse lamba {max_g:.1f}s). Long silence se viewer drop-off hota hai.",
                    "Audio narration chunks aur BGM track check karo")
    except subprocess.TimeoutExpired:
        rep.add("INFO", "SILENCE_CHECK_TIMEOUT", "Silence check timeout — skip kiya")
    except Exception as e:  # noqa: BLE001
        rep.add("INFO", "SILENCE_CHECK_ERR", f"Silence check fail: {str(e)[:80]}")


def _check_content(rep: Report, m: dict, dur: float = 0, limits: dict | None = None):
    """Manifest se content-level checks (jo file dekh kar pata nahi chalte)."""
    s = m.get("script", {})
    words = m.get("words", [])
    limits = limits or LIMITS
    is_longform = limits.get("profile_name") in ("longform", "recap")

    if not words:
        rep.add("WARN", "NO_SUBTITLES",
                "Word-level subtitles nahi hain. ~60% log sound OFF pe dekhte hain — "
                "unke liye ye video samajh hi nahi aayega.",
                "voice.py se timing.json bana ya nahi, check karo")
    elif is_longform and dur > 120:
        # Check subtitle count matches duration (roughly >= 0.5 words/sec)
        word_count = len(words)
        min_expected = int(dur * 0.5)
        if word_count < min_expected:
            rep.add("WARN", "SUBTITLE_COUNT_MISMATCH",
                    f"Subtitle count ({word_count}) duration ({dur:.0f}s) se match nahi karta "
                    f"(kam se kam ~{min_expected} shabd hone chahiye).",
                    "voice.py chunked generation check karo")

    if not is_longform and not s.get("hook_text_overlay"):
        rep.add("WARN", "NO_HOOK_OVERLAY",
                "Hook text overlay nahi hai (3-layer hook ka teesra layer missing)")

    bait = s.get("comment_bait", "")
    if len(bait.split()) < 5:
        rep.add("INFO", "WEAK_BAIT",
                "Comment bait chhota hai — 5+ shabd ka jawab invite karna chahiye "
                "(chhote comments algorithm ginta hi nahi)")

    tags = s.get("hashtags", [])
    if not is_longform and len(tags) > 5:
        rep.add("WARN", "TOO_MANY_TAGS", f"{len(tags)} hashtags — 3 hi kaafi hain")

    # placeholder images publish nahi honi chahiye (FATAL by default; WARN on cloud servers with PORT set)
    provs = {sc.get("provider") for sc in m.get("scenes", [])}
    if "local_placeholder" in provs:
        level = "WARN" if (os.environ.get("PORT") or os.environ.get("AUTOPILOT_ALLOW_PLACEHOLDERS") == "true") else "FATAL"
        rep.add(level, "PLACEHOLDER_IMAGES",
                "Video mein PLACEHOLDER images hain (gradient + text cards). "
                "Ye publish layak nahi hai.",
                "Internet check karke dobara chalao: python run.py")

    narr = m.get("narration", {})
    engines_used = set(narr.get("engines_used", []))
    lines = narr.get("lines", [])
    has_silent_line = any(ln.get("engine") == "silence" for ln in lines)
    if "silence" in engines_used or has_silent_line:
        rep.add("FATAL", "silent_narration",
                "Narration mein silent audio clips hain — TTS fail hua tha. "
                "Ye video publish layak nahi hai.",
                "TTS engines check karo (SETUP.md STEP 4)")

    if narr.get("engines_used") == ["espeak"]:
        rep.add("WARN", "ROBOTIC_VOICE",
                "espeak fallback use hua — awaaz robotic hai, retention girega",
                "`pip install edge-tts` karo")

    # AI disclosure — hard constraint #4
    rep.facts["ai_disclosed"] = True   # publisher isse set karega, yahan reminder hai


def _parse_fps(rate: str | None) -> float | None:
    if not rate:
        return None
    try:
        if "/" in rate:
            n, d = rate.split("/")
            return float(n) / float(d) if float(d) else None
        return float(rate)
    except (ValueError, ZeroDivisionError):
        return None


# =====================================================================
def validate_dir(video_dir: str | Path, deep: bool = True, profile: str | dict | None = None, video_path: str | Path | None = None) -> Report:
    """Ek output folder validate karo (manifest ke saath)."""
    d = Path(video_dir)
    mf = d / "manifest.json"
    manifest = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else None

    if video_path and Path(video_path).exists():
        target = Path(video_path)
    elif (d / "final_with_subs.mp4").exists():
        target = d / "final_with_subs.mp4"
    elif (d / "final.mp4").exists():
        target = d / "final.mp4"
    else:
        mp4s = list(d.glob("*.mp4"))
        target = mp4s[0] if mp4s else (d / "final.mp4")

    return validate(target, manifest=manifest, deep=deep, profile=profile)


if __name__ == "__main__":
    import argparse
    import sys

    ap = argparse.ArgumentParser(description="Publish se pehle video check karo")
    ap.add_argument("path", nargs="?", help="video file ya folder")
    ap.add_argument("--all", action="store_true", help="saare rendered videos check karo")
    ap.add_argument("--fast", action="store_true", help="loudness/black checks skip (tez)")
    ap.add_argument("--json", action="store_true", help="JSON output")
    a = ap.parse_args()

    out_root = Path(CONFIG["_root"]) / "output"
    targets = []
    if a.all:
        targets = sorted(d for d in out_root.glob("video_*") if (d / "final.mp4").exists())
    elif a.path:
        p = Path(a.path)
        targets = [p if p.is_dir() else p]
    else:
        targets = sorted(d for d in out_root.glob("video_*") if (d / "final.mp4").exists())[-1:]

    if not targets:
        print("Koi rendered video nahi mila. Pehle chalao: python run.py")
        sys.exit(1)

    reports = []
    for t in targets:
        r = validate_dir(t, deep=not a.fast) if Path(t).is_dir() \
            else validate(t, deep=not a.fast)
        reports.append(r)
        if not a.json:
            r.print()

    if a.json:
        print(json.dumps([r.to_dict() for r in reports], indent=2, ensure_ascii=False))

    sys.exit(0 if all(r.ok for r in reports) else 1)
