"""
pipeline/blender_3d_engine.py — Headless Blender 4.5+ EEVEE Next 3D Scene Engine.

Generates true 3D anime/manhwa recap diorama shots using local Blender (EEVEE Next):
  - Fast GPU-friendly EEVEE Next lighting (raytracing disabled by default for 2-3x
    faster frame times while keeping specular highlights, area lights, and GPU FOG_GLOW)
  - Procedural 3D Dungeon environments (Hapjeong subway platform, subway train rails,
    mossy descending stairs, flooded swamp cavern, Demon Stardust ritual cylinders,
    Shadow Arise arena, and Golden Quest holographic chamber)
  - Sculpted smooth-shaded 3D Hero rigs (Sung Jinwoo, Sung Suho + billowing shadow
    cloak + crescent daggers), Shadow Goblin army ("ARISE"), Steel-Fanged Lycans,
    Blue Poison-Fang Kasaka Serpent, and towering Stardust-Empowered Horned Demon
  - Native 3D emissive HUD Typography with dark contrasting backplate
  - Uniform-gutter auto-cropped (white/black/gray) 3D holographic Manga Panel projection
    with gamma-balanced crisp ink shaders (zero washout) and live Ken Burns UV scale.

All temp files and Blender shader caches can be pinned off C: (e.g., D:\\AUTOPILOT_3D\\temp)
to preserve system drive disk headroom.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops

from core.ffmpeg import ffmpeg_bin

DEFAULT_BLENDER_CANDIDATES = [
    r"D:\AUTOPILOT_3D\blender\blender.exe",
    r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
    r"C:\Program Files\Blender Foundation\Blender 4.4\blender.exe",
    r"C:\Program Files\Blender Foundation\Blender 4.3\blender.exe",
]


@dataclass
class BlenderShotSpec:
    """Declarative specification for one Blender 3D rendered shot."""

    shot_id: str
    duration_sec: float
    environment: str = "dungeon_wolves"       # dungeon_wolves | system_hologram | subway_stairs | swamp_boss | panel_sanctuary | subway_rails | demon_factory | gold_quest | crimson_gate
    mood: str = "cyan_system"                 # crimson_danger | cyan_system | abyss_blue | emerald_title | amber_flashback | violet_boss | shadow_arise | gold_quest | blue_flame | beast_silver
    camera_motion: str = "dolly_in"           # dolly_in | orbit_left | orbit_right | stairs_descend | impact_shake | low_angle_tower | hero_sweep | tactical_overhead
    action_preset: str = "monolith_lore"      # wolf_battle | jinwoo_slash | system_hud | stairs_walk | kasaka_boss | monolith_lore | suho_arise | demon_boss | suho_duel | brocky_arise | crimson_rift
    panel_path: str | None = None
    panel_layout: str = "split_action"        # floating_cinema | panel_scroll | split_action
    hud_title: str = ""
    fps: int = 24
    width: int = 1920
    height: int = 1080
    samples: int = 3
    use_raytracing: bool = False
    extra: dict[str, Any] = field(default_factory=dict)

    def frame_count(self) -> int:
        return max(12, int(round(max(0.5, float(self.duration_sec)) * max(12, int(self.fps)))))


def find_blender_bin(explicit: str | Path | None = None) -> Path:
    """Locate blender.exe cleanly, preferring BLENDER_BIN env var or D:\\AUTOPILOT_3D\\blender."""
    candidates: list[str | Path] = []
    if explicit:
        candidates.append(explicit)
    env_bin = os.environ.get("BLENDER_BIN", "").strip()
    if env_bin:
        candidates.append(env_bin)
    candidates.extend(DEFAULT_BLENDER_CANDIDATES)
    which_bin = shutil.which("blender")
    if which_bin:
        candidates.append(which_bin)

    for cand in candidates:
        p = Path(cand)
        if p.exists() and p.is_file():
            return p

    raise FileNotFoundError(
        "Blender executable not found. Install Blender 4.x portable onto D:\\AUTOPILOT_3D\\blender "
        "or set BLENDER_BIN environment variable."
    )


def build_isolated_blender_env(work_root: str | Path = r"D:\AUTOPILOT_3D") -> dict[str, str]:
    """Build process env pinning TMP/TEMP and Blender user config dirs away from C:."""
    root = Path(work_root)
    tmp_dir = root / "temp"
    cfg_dir = root / "blender_cfg"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    cfg_dir.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["TMP"] = str(tmp_dir)
    env["TEMP"] = str(tmp_dir)
    env["TMPDIR"] = str(tmp_dir)
    env["BLENDER_USER_CONFIG"] = str(cfg_dir)
    env["BLENDER_USER_DATAFILES"] = str(cfg_dir)
    return env


def _is_uniform_gutter(sample: list[tuple[int, int, int]], tol: int = 10) -> bool:
    """Return True if sampled horizontal pixel row is uniform solid white, black, or gray."""
    if not sample:
        return False
    r0, g0, b0 = sample[0]
    # Pure white OR uniform gray/black webtoon gutter padding
    if all(abs(r - r0) <= tol and abs(g - g0) <= tol and abs(b - b0) <= tol for r, g, b in sample):
        return True
    # Also catch bright near-white with faint JPEG noise
    if all(r > 236 and g > 236 and b > 236 for r, g, b in sample):
        return True
    return False


def crop_panel_margins(src_path: str | Path, out_dir: str | Path, pad: int = 4) -> Path:
    """
    Trim solid pure-white, black, or uniform gray webtoon gutters off panel top/bottom/sides
    so 3D holographic screens never show distracting blank edge bars inside dark dungeons.
    """
    src = Path(src_path)
    dst_dir = Path(out_dir)
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / f"clean_{src.stem}.jpg"
    if dst.exists() and dst.stat().st_size > 1024:
        return dst

    with Image.open(src) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        white_bg = Image.new("RGB", (w, h), (255, 255, 255))
        diff = ImageChops.difference(rgb, white_bg)
        lut = [0 if i < 16 else 255 for i in range(256)]
        mask = diff.convert("L").point(lut)
        bbox = mask.getbbox()
        if bbox:
            x0, y0, x1, y1 = bbox
            x0 = max(0, x0 - pad)
            y0 = max(0, y0 - pad)
            x1 = min(w, x1 + pad)
            y1 = min(h, y1 + pad)
            if (x1 - x0) >= 120 and (y1 - y0) >= max(120, int(h * 0.28)):
                rgb = rgb.crop((x0, y0, x1, y1))

        px = rgb.load()
        cw, ch = rgb.size
        top = 0
        while top < int(ch * 0.45):
            sample = [px[x, top] for x in range(0, cw, max(1, cw // 28))]
            if _is_uniform_gutter(sample):
                top += 2
            else:
                break
        bot = ch - 1
        while bot > top + max(120, int(ch * 0.30)):
            sample = [px[x, bot] for x in range(0, cw, max(1, cw // 28))]
            if _is_uniform_gutter(sample):
                bot -= 2
            else:
                break
        if bot - top > 120:
            rgb = rgb.crop((0, top, cw, bot + 1))

        rgb.save(dst, "JPEG", quality=95, optimize=True)
    return dst


def build_manifest_payload(
    shots: list[BlenderShotSpec],
    frames_root: str | Path,
    *,
    clean_panels_dir: str | Path | None = None,
    render_format: str = "JPEG",
    jpeg_quality: int = 95,
) -> dict[str, Any]:
    """Serialize batch render payload consumed by the headless Blender worker script."""
    serialized = []
    for s in shots:
        d = asdict(s)
        if clean_panels_dir and s.panel_path and Path(s.panel_path).exists():
            d["panel_path"] = str(crop_panel_margins(s.panel_path, clean_panels_dir))
        serialized.append(d)

    return {
        "frames_root": str(Path(frames_root)),
        "render_format": render_format,
        "jpeg_quality": int(jpeg_quality),
        "shots": serialized,
    }


def _worker_script_path(work_dir: Path) -> Path:
    """Write the self-contained Blender bpy worker script inside work_dir and return its path."""
    script_path = work_dir / "_blender_worker.py"
    script_path.write_text(_BLENDER_WORKER_SOURCE, encoding="utf-8")
    return script_path


def encode_frames_to_mp4(
    frames_dir: Path,
    out_mp4: Path,
    *,
    fps: int = 24,
    duration_sec: float | None = None,
    crf: int = 18,
    ext: str = "jpg",
) -> Path:
    """Encode rendered image sequence in frames_dir into crisp H.264 MP4."""
    ff = ffmpeg_bin()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    pattern = str(frames_dir / f"f_%04d.{ext}")
    cmd = [
        ff, "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
        "-framerate", str(fps),
        "-i", pattern,
    ]
    if duration_sec and duration_sec > 0:
        cmd += ["-t", f"{duration_sec:.3f}"]
    cmd += [
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", str(crf),
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)
    if not out_mp4.exists() or out_mp4.stat().st_size < 1024:
        raise RuntimeError(f"FFmpeg encode produced invalid clip: {out_mp4}")
    return out_mp4


def render_shots_batch(
    shots: list[BlenderShotSpec],
    *,
    work_dir: str | Path,
    out_videos_dir: str | Path,
    blender_bin: str | Path | None = None,
    work_root_env: str | Path = r"D:\AUTOPILOT_3D",
    keep_frames: bool = False,
    render_format: str = "JPEG",
    chunk_size: int = 6,
) -> list[Path]:
    """
    Execute Blender headless over all shots in checkpointed chunks (auto-skipping cached MP4s),
    encode per-shot MP4 clips, and optionally prune raw frames after each chunk completes.
    """
    if not shots:
        return []

    exe = find_blender_bin(blender_bin)
    wdir = Path(work_dir)
    vdir = Path(out_videos_dir)
    frames_root = wdir / "frames"
    clean_panels = wdir / "clean_panels"
    wdir.mkdir(parents=True, exist_ok=True)
    vdir.mkdir(parents=True, exist_ok=True)
    frames_root.mkdir(parents=True, exist_ok=True)
    clean_panels.mkdir(parents=True, exist_ok=True)

    ext = "png" if render_format.upper() == "PNG" else "jpg"
    manifest_file = wdir / "blender_manifest.json"
    manifest = build_manifest_payload(
        shots, frames_root, clean_panels_dir=clean_panels, render_format=render_format
    )
    manifest_file.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    worker = _worker_script_path(wdir)
    env = build_isolated_blender_env(work_root_env)

    pending_shots = []
    out_clips: list[Path] = []
    for s in shots:
        clip_path = vdir / f"{s.shot_id}.mp4"
        out_clips.append(clip_path)
        if not (clip_path.exists() and clip_path.stat().st_size > 20_000):
            pending_shots.append(s)

    step = max(1, int(chunk_size))
    for i in range(0, len(pending_shots), step):
        chunk = pending_shots[i : i + step]
        pending_manifest = build_manifest_payload(
            chunk, frames_root, clean_panels_dir=clean_panels, render_format=render_format
        )
        pending_file = wdir / "blender_manifest_pending.json"
        pending_file.write_text(json.dumps(pending_manifest, indent=2), encoding="utf-8")

        proc = subprocess.run(
            [str(exe), "-b", "--python", str(worker), "--", str(pending_file)],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            tail = (proc.stdout or "")[-2000:] + "\n" + (proc.stderr or "")[-2000:]
            raise RuntimeError(f"Blender batch render failed (code={proc.returncode}):\n{tail}")

        for s in chunk:
            s_frames = frames_root / s.shot_id
            clip_path = vdir / f"{s.shot_id}.mp4"
            encode_frames_to_mp4(
                s_frames,
                clip_path,
                fps=s.fps,
                duration_sec=s.duration_sec,
                ext=ext,
            )
            if not keep_frames:
                shutil.rmtree(s_frames, ignore_errors=True)
        print(
            f"  [3D Chunk] Encoded {min(i + step, len(pending_shots))}/{len(pending_shots)} pending shots cleanly.",
            flush=True,
        )

    return out_clips


def render_thumbnail_frame(
    out_png: str | Path,
    *,
    panel_path: str | Path | None = None,
    hud_title: str = "",
    environment: str = "swamp_boss",
    mood: str = "violet_boss",
    action_preset: str = "kasaka_boss",
    suit: str = "shadow",
    work_dir: str | Path = r"D:\AUTOPILOT_3D\temp\thumb_work",
    blender_bin: str | Path | None = None,
) -> Path:
    """Render a dramatic 1280x720 3D keyframe hero image for the YouTube thumbnail."""
    exe = find_blender_bin(blender_bin)
    wdir = Path(work_dir)
    frames_root = wdir / "frames"
    clean_panels = wdir / "clean_panels"
    wdir.mkdir(parents=True, exist_ok=True)
    frames_root.mkdir(parents=True, exist_ok=True)
    clean_panels.mkdir(parents=True, exist_ok=True)

    shot = BlenderShotSpec(
        shot_id="thumb_hero",
        duration_sec=0.5,
        environment=environment,
        mood=mood,
        camera_motion="low_angle_tower",
        action_preset=action_preset,
        panel_path=str(panel_path) if panel_path else None,
        panel_layout="split_action",
        hud_title=hud_title,
        fps=12,
        width=1280,
        height=720,
        samples=8,
        use_raytracing=False,
        extra={"single_frame": True, "suit": suit},
    )
    manifest_file = wdir / "thumb_manifest.json"
    manifest_file.write_text(
        json.dumps(
            build_manifest_payload(
                [shot], frames_root, clean_panels_dir=clean_panels, render_format="PNG"
            ),
            indent=2,
        ),
        encoding="utf-8",
    )
    worker = _worker_script_path(wdir)
    env = build_isolated_blender_env()

    proc = subprocess.run(
        [str(exe), "-b", "--python", str(worker), "--", str(manifest_file)],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        tail = (proc.stdout or "")[-1500:] + "\n" + (proc.stderr or "")[-1500:]
        raise RuntimeError(f"Blender thumbnail render failed:\n{tail}")

    src = frames_root / "thumb_hero" / "f_0001.png"
    if not src.exists():
        raise RuntimeError(f"Expected rendered thumbnail frame missing: {src}")

    dst = Path(out_png)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    shutil.rmtree(frames_root / "thumb_hero", ignore_errors=True)
    return dst


# =====================================================================
# HEADLESS BLENDER 4.5.9 BPY WORKER SOURCE
# =====================================================================
_BLENDER_WORKER_SOURCE = r'''
import json
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

MOOD_PALETTES = {
    "crimson_danger": {
        "bg": (0.042, 0.012, 0.022, 1.0),
        "key": (1.0, 0.24, 0.18),
        "rim": (0.20, 0.78, 1.0),
        "accent": (1.0, 0.22, 0.16, 1.0),
    },
    "cyan_system": {
        "bg": (0.014, 0.032, 0.068, 1.0),
        "key": (0.18, 0.82, 1.0),
        "rim": (0.48, 0.55, 1.0),
        "accent": (0.16, 0.88, 1.0, 1.0),
    },
    "abyss_blue": {
        "bg": (0.012, 0.026, 0.056, 1.0),
        "key": (0.24, 0.62, 0.95),
        "rim": (0.16, 0.95, 0.72),
        "accent": (0.18, 0.74, 1.0, 1.0),
    },
    "emerald_title": {
        "bg": (0.012, 0.038, 0.030, 1.0),
        "key": (0.18, 0.94, 0.58),
        "rim": (0.18, 0.70, 1.0),
        "accent": (0.20, 1.0, 0.64, 1.0),
    },
    "amber_flashback": {
        "bg": (0.036, 0.024, 0.014, 1.0),
        "key": (1.0, 0.72, 0.28),
        "rim": (0.38, 0.60, 0.98),
        "accent": (1.0, 0.66, 0.20, 1.0),
    },
    "violet_boss": {
        "bg": (0.026, 0.014, 0.055, 1.0),
        "key": (0.64, 0.28, 1.0),
        "rim": (1.0, 0.45, 0.14),
        "accent": (0.42, 0.72, 1.0, 1.0),
    },
    "shadow_arise": {
        "bg": (0.016, 0.010, 0.045, 1.0),
        "key": (0.52, 0.22, 1.0),
        "rim": (0.15, 0.95, 0.88),
        "accent": (0.62, 0.28, 1.0, 1.0),
    },
    "blue_flame": {
        "bg": (0.008, 0.022, 0.062, 1.0),
        "key": (0.16, 0.72, 1.0),
        "rim": (0.85, 0.25, 0.45),
        "accent": (0.22, 0.84, 1.0, 1.0),
    },
    "gold_quest": {
        "bg": (0.028, 0.022, 0.010, 1.0),
        "key": (1.0, 0.78, 0.20),
        "rim": (0.25, 0.65, 1.0),
        "accent": (1.0, 0.82, 0.24, 1.0),
    },
    "beast_silver": {
        "bg": (0.016, 0.018, 0.048, 1.0),
        "key": (0.72, 0.85, 1.0),
        "rim": (1.0, 0.24, 0.32),
        "accent": (0.35, 0.82, 1.0, 1.0),
    },
}


def set_bsdf_input(bsdf, names, value):
    for name in names:
        sock = bsdf.inputs.get(name)
        if sock is not None:
            sock.default_value = value
            return True
    return False


def smooth_obj(obj):
    if obj and obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = True


def make_material(
    name,
    base_color=(0.08, 0.10, 0.16, 1.0),
    roughness=0.35,
    metallic=0.1,
    emission_color=None,
    emission_strength=0.0,
    alpha=1.0,
):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        set_bsdf_input(bsdf, ["Base Color"], base_color)
        set_bsdf_input(bsdf, ["Roughness"], roughness)
        set_bsdf_input(bsdf, ["Metallic"], metallic)
        if emission_color is not None and emission_strength > 0:
            set_bsdf_input(bsdf, ["Emission Color", "Emission"], emission_color)
            set_bsdf_input(bsdf, ["Emission Strength"], emission_strength)
        if alpha < 0.999:
            set_bsdf_input(bsdf, ["Alpha"], alpha)
            if hasattr(mat, "blend_method"):
                mat.blend_method = "BLEND"
    return mat


def clear_scene(shot):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    avail = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in avail else "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = int(shot.get("samples", 3))
    # Speed optimization: disable heavy per-frame screen raytracing by default while keeping crisp area lights + bloom
    try:
        scene.eevee.use_raytracing = bool(shot.get("use_raytracing", False))
    except Exception:
        pass
    try:
        scene.eevee.shadow_ray_count = 1
        scene.eevee.shadow_step_count = 4
    except Exception:
        pass

    scene.render.resolution_x = int(shot.get("width", 1920))
    scene.render.resolution_y = int(shot.get("height", 1080))
    scene.render.resolution_percentage = 100
    scene.render.fps = int(shot.get("fps", 24))

    fmt = shot.get("_render_format", "JPEG").upper()
    if fmt == "PNG":
        scene.render.image_settings.file_format = "PNG"
    else:
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.quality = int(shot.get("_jpeg_quality", 95))

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.view_transform = "Standard"

    pal = MOOD_PALETTES.get(shot.get("mood", "cyan_system"), MOOD_PALETTES["cyan_system"])

    world = bpy.data.worlds.new("RecapWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = pal["bg"]
        bg.inputs[1].default_value = 1.15

    # GPU Compositor Fog Glow bloom with threshold > 0.92 so only real emissive elements bloom
    scene.use_nodes = True
    try:
        scene.render.compositor_device = "GPU"
    except Exception:
        pass
    tree = scene.node_tree
    rl = tree.nodes.get("Render Layers")
    comp = tree.nodes.get("Composite")
    if rl and comp:
        glare = tree.nodes.new("CompositorNodeGlare")
        glare.glare_type = "FOG_GLOW"
        glare.quality = "LOW"
        glare.threshold = 0.95
        glare.size = 7
        glare.mix = 0.0
        tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], comp.inputs["Image"])

    return scene, pal


def setup_lighting(pal):
    bpy.ops.object.light_add(type="AREA", location=(-3.2, -4.5, 4.8))
    key = bpy.context.active_object
    key.data.energy = 420.0
    key.data.color = pal["key"]
    key.data.size = 4.2
    key.rotation_euler = (math.radians(52), 0.0, math.radians(-22))

    # Disable shadows on secondary rim/fill/sun lights for 3-4x faster EEVEE Next frame times
    bpy.ops.object.light_add(type="AREA", location=(-1.8, 6.2, 4.4))
    rim = bpy.context.active_object
    rim.data.energy = 580.0
    rim.data.color = pal["rim"]
    rim.data.size = 4.5
    rim.data.use_shadow = False
    rim.rotation_euler = (math.radians(-68), 0.0, math.radians(170))

    bpy.ops.object.light_add(type="POINT", location=(-2.0, -1.5, 2.5))
    fill = bpy.context.active_object
    fill.data.energy = 140.0
    fill.data.color = (0.76, 0.86, 1.0)
    fill.data.use_shadow = False

    bpy.ops.object.light_add(type="SUN", location=(0, 0, 12))
    sun = bpy.context.active_object
    sun.data.energy = 1.20
    sun.data.color = (0.80, 0.88, 1.0)
    sun.data.use_shadow = False
    sun.rotation_euler = (math.radians(40), math.radians(15), 0.0)


def build_environment(env_name, pal, n_frames):
    bpy.ops.mesh.primitive_plane_add(size=70.0, location=(0.0, 6.0, 0.0))
    floor = bpy.context.active_object
    if env_name == "swamp_boss":
        fmat = make_material(
            "SwampWater", (0.015, 0.048, 0.095, 1.0), roughness=0.06, metallic=0.45,
            emission_color=(0.04, 0.18, 0.34, 1.0), emission_strength=0.35,
        )
    elif env_name in ("system_hologram", "gold_quest"):
        fmat = make_material("VoidMirror", (0.012, 0.018, 0.038, 1.0), roughness=0.10, metallic=0.65)
    else:
        fmat = make_material(
            "DungeonStone", (0.028, 0.034, 0.052, 1.0), roughness=0.22, metallic=0.22,
            emission_color=(pal["accent"][0]*0.06, pal["accent"][1]*0.06, pal["accent"][2]*0.09, 1.0),
            emission_strength=0.16,
        )
    floor.data.materials.append(fmat)

    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 15.5, 4.0))
    back_wall = bpy.context.active_object
    back_wall.rotation_euler = (math.radians(90), 0.0, 0.0)
    bmat = make_material(
        "HorizonGlow", (0.02, 0.03, 0.06, 1.0), roughness=0.9,
        emission_color=(pal["accent"][0]*0.22, pal["accent"][1]*0.22, pal["accent"][2]*0.30, 1.0),
        emission_strength=0.55,
    )
    back_wall.data.materials.append(bmat)

    pillar_mat = make_material("ConcretePillar", (0.055, 0.065, 0.090, 1.0), roughness=0.62, metallic=0.12)
    rail_mat = make_material("SteelRail", (0.28, 0.32, 0.40, 1.0), roughness=0.25, metallic=0.88)
    rune_mat = make_material("ManaRuneGlow", pal["accent"], roughness=0.2,
                             emission_color=pal["accent"], emission_strength=3.8)

    if env_name in ("dungeon_wolves", "swamp_boss", "panel_sanctuary", "subway_rails", "demon_factory"):
        for side in (-1, 1):
            for idx in range(5):
                y_pos = -0.5 + idx * 3.8
                x_pos = side * 4.8
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x_pos, y_pos, 3.0))
                pil = bpy.context.active_object
                pil.scale = (0.55, 0.55, 6.2)
                pil.data.materials.append(pillar_mat)

                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x_pos - side * 0.28, y_pos, 2.8))
                strip = bpy.context.active_object
                strip.scale = (0.05, 0.12, 4.5)
                strip.data.materials.append(rune_mat)

        for idx in range(5):
            y_pos = -0.5 + idx * 3.8
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, y_pos, 5.9))
            beam = bpy.context.active_object
            beam.scale = (10.6, 0.42, 0.45)
            beam.data.materials.append(pillar_mat)

            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-1.4, y_pos + 1.4, 5.55))
            lamp = bpy.context.active_object
            lamp.scale = (2.4, 0.14, 0.06)
            lamp.data.materials.append(rune_mat)

        if env_name == "subway_rails":
            # Steel subway train rails + sleepers along floor
            for rx in (-2.6, -1.1):
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx, 5.0, 0.05))
                rail = bpy.context.active_object
                rail.scale = (0.10, 22.0, 0.08)
                rail.data.materials.append(rail_mat)
            for ty in range(-1, 14):
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-1.85, ty * 1.1, 0.02))
                tie = bpy.context.active_object
                tie.scale = (2.2, 0.22, 0.04)
                tie.data.materials.append(pillar_mat)

        if env_name == "demon_factory":
            # Deep cobalt Mistborne containment columns (opaque glass-metallic for fast sharp EEVEE shading)
            cyl_mat = make_material("BlueFireCyl", (0.04, 0.25, 0.55, 1.0), roughness=0.14, metallic=0.45,
                                    emission_color=(0.06, 0.42, 0.95, 1.0), emission_strength=1.45)
            ring_cyl_mat = make_material("BlueFireRing", (0.15, 0.82, 1.0, 1.0), roughness=0.1,
                                         emission_color=(0.15, 0.82, 1.0, 1.0), emission_strength=3.6)
            for cx, cy in [(-3.6, 6.2), (-0.8, 7.6), (1.8, 8.2)]:
                bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.44, depth=4.6, location=(cx, cy, 2.3))
                cyl = bpy.context.active_object
                smooth_obj(cyl)
                cyl.data.materials.append(cyl_mat)
                for rz in (0.4, 2.3, 4.2):
                    bpy.ops.mesh.primitive_torus_add(major_radius=0.48, minor_radius=0.035, location=(cx, cy, rz))
                    rc = bpy.context.active_object
                    rc.data.materials.append(ring_cyl_mat)

        bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.022, location=(-2.1, 1.6, 0.04))
        ring = bpy.context.active_object
        ring.data.materials.append(rune_mat)
        ring.keyframe_insert(data_path="rotation_euler", frame=1)
        ring.rotation_euler = (0.0, 0.0, math.radians(90))
        ring.keyframe_insert(data_path="rotation_euler", frame=n_frames)

    if env_name == "subway_stairs":
        moss_mat = make_material("CreepingMoss", (0.03, 0.26, 0.12, 1.0), roughness=0.75,
                                 emission_color=(0.05, 0.45, 0.22, 1.0), emission_strength=0.75)
        for st in range(26):
            y_pos = st * 0.72 - 1.5
            z_pos = 1.6 - st * 0.30
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.8, y_pos, z_pos))
            step = bpy.context.active_object
            step.scale = (4.6, 0.75, 0.30)
            step.data.materials.append(pillar_mat)

            if st % 3 == 0:
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-2.8 + (st % 2) * 3.8, y_pos, z_pos + 0.18))
                patch = bpy.context.active_object
                patch.scale = (0.55, 0.45, 0.08)
                patch.data.materials.append(moss_mat)

    if env_name in ("system_hologram", "gold_quest", "crimson_gate"):
        ring_mat = make_material("ArcaneRing", pal["accent"], roughness=0.1,
                                 emission_color=pal["accent"], emission_strength=4.5)
        ring_loc = (-1.4, 2.2, 0.08) if env_name != "crimson_gate" else (-1.8, 3.6, 2.0)
        ring_rot = (0.0, 0.0, 0.0) if env_name != "crimson_gate" else (math.radians(90), 0.0, 0.0)
        for r_idx, rad in enumerate((3.2, 2.25)):
            bpy.ops.mesh.primitive_torus_add(
                major_radius=rad if env_name != "crimson_gate" else rad * 0.65,
                minor_radius=0.03,
                location=(ring_loc[0], ring_loc[1] + (0.0 if env_name != "crimson_gate" else r_idx * 0.15), ring_loc[2] + (r_idx * 0.05 if env_name != "crimson_gate" else 0.0)),
                rotation=ring_rot,
            )
            ring = bpy.context.active_object
            ring.data.materials.append(ring_mat)
            if env_name != "crimson_gate":
                ring.keyframe_insert(data_path="rotation_euler", frame=1)
                ring.rotation_euler = (0.0, 0.0, math.radians(120 * (1 if r_idx == 0 else -1)))
                ring.keyframe_insert(data_path="rotation_euler", frame=n_frames)
            else:
                ring.keyframe_insert(data_path="scale", frame=1)
                ring.scale = (1.15, 1.15, 1.15)
                ring.keyframe_insert(data_path="scale", frame=n_frames)

    rng = random.Random(hash(env_name) & 0xFFFFFFFF)
    ember_mat = make_material("ManaEmber", pal["accent"], emission_color=pal["accent"], emission_strength=5.2)
    for _ in range(9):
        x0 = rng.uniform(-5.0, 3.0)
        y0 = rng.uniform(-1.0, 10.0)
        z0 = rng.uniform(0.25, 4.2)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(0.022, 0.052), location=(x0, y0, z0))
        em = bpy.context.active_object
        smooth_obj(em)
        em.data.materials.append(ember_mat)
        em.keyframe_insert(data_path="location", frame=1)
        em.location = (x0 + rng.uniform(-0.65, 0.65), y0 + rng.uniform(-0.5, 0.5), z0 + rng.uniform(0.6, 1.8))
        em.keyframe_insert(data_path="location", frame=n_frames)


def build_hunter_hero(location=(-2.35, 1.15, 0.0), yaw_deg=26.0, n_frames=96, mode="idle", suit="shadow"):
    """
    Smooth articulated 3D Hunter Hero (Sung Jinwoo or Sung Suho).
    suit='hazmat': yellow collection suit; 'beast': Gray Beast Possession (white hair + crimson gauntlets);
    'shadow': classic dark hunter coat + billowing shadow cloak.
    """
    if suit == "hazmat":
        coat_color = (0.72, 0.52, 0.10, 1.0)
        coat_emit = (0.25, 0.18, 0.02, 1.0)
        eye_color = (0.25, 0.88, 1.0, 1.0)
        hair_col = (0.02, 0.025, 0.04, 1.0)
    elif suit == "beast":
        coat_color = (0.04, 0.045, 0.07, 1.0)
        coat_emit = (0.14, 0.25, 0.65, 1.0)
        eye_color = (0.30, 0.90, 1.0, 1.0)
        hair_col = (0.85, 0.90, 0.98, 1.0)
    else:
        coat_color = (0.04, 0.05, 0.085, 1.0)
        coat_emit = (0.10, 0.16, 0.36, 1.0)
        eye_color = (0.45, 0.72, 1.0, 1.0)
        hair_col = (0.02, 0.025, 0.04, 1.0)

    cloak_mat = make_material("HeroCoat", coat_color, roughness=0.45, metallic=0.14,
                              emission_color=coat_emit, emission_strength=0.45)
    pant_mat = make_material("HeroPants", (0.10, 0.12, 0.18, 1.0), roughness=0.55)
    skin_mat = make_material("HeroSkin", (0.60, 0.44, 0.36, 1.0), roughness=0.45)
    eye_mat = make_material("HeroEye", eye_color, emission_color=eye_color, emission_strength=8.5)
    blade_mat = make_material(
        "HeroDagger",
        (0.85, 0.20, 0.22, 1.0) if suit == "beast" else (0.72, 0.88, 1.0, 1.0),
        roughness=0.12, metallic=0.90,
        emission_color=(1.0, 0.25, 0.20, 1.0) if suit == "beast" else eye_color,
        emission_strength=2.6,
    )

    root = bpy.data.objects.new("HeroRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = location
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))

    # Tapered athletic torso + pauldrons + billowing rear cape
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.18, radius2=0.29, depth=0.72, location=(0, 0, 1.15))
    torso = bpy.context.active_object
    torso.scale = (1.16, 0.68, 1.0)
    smooth_obj(torso)
    torso.data.materials.append(cloak_mat)
    torso.parent = root

    for sx in (-0.28, 0.28):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.125, location=(sx, 0.0, 1.44))
        sh = bpy.context.active_object
        sh.scale = (1.15, 0.9, 0.72)
        smooth_obj(sh)
        sh.data.materials.append(cloak_mat)
        sh.parent = root

    # Flowing tapered shadow cape on back
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.38, radius2=0.18, depth=1.12, location=(0, 0.24, 0.86))
    cape = bpy.context.active_object
    cape.scale = (1.05, 0.25, 1.0)
    cape.rotation_euler = (math.radians(-16), 0.0, 0.0)
    smooth_obj(cape)
    cape.data.materials.append(cloak_mat)
    cape.parent = root
    cape.keyframe_insert(data_path="rotation_euler", frame=1)
    cape.rotation_euler = (math.radians(-26), math.radians(5), 0.0)
    cape.keyframe_insert(data_path="rotation_euler", frame=max(6, n_frames // 2))
    cape.rotation_euler = (math.radians(-18), math.radians(-4), 0.0)
    cape.keyframe_insert(data_path="rotation_euler", frame=n_frames)

    # Head + hood/spiky anime silhouette
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.16, location=(0, 0.0, 1.72))
    head = bpy.context.active_object
    head.scale = (0.95, 1.05, 1.12)
    smooth_obj(head)
    head.data.materials.append(cloak_mat if suit == "hazmat" else skin_mat)
    head.parent = root

    if suit != "hazmat":
        hair_mat = make_material("HeroHair", hair_col, roughness=0.40,
                                 emission_color=(0.35, 0.50, 0.85, 1.0) if suit == "beast" else None,
                                 emission_strength=0.35 if suit == "beast" else 0.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.175, location=(0, 0.03, 1.77))
        hair = bpy.context.active_object
        smooth_obj(hair)
        hair.data.materials.append(hair_mat)
        hair.parent = root
        for hx, hy, hz, rx, rz in [
            (0.0, -0.14, 1.84, 52, 0),
            (-0.11, -0.11, 1.82, 48, 25),
            (0.11, -0.11, 1.82, 48, -25),
        ]:
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.065, radius2=0.005, depth=0.22, location=(hx, hy, hz))
            spk = bpy.context.active_object
            spk.rotation_euler = (math.radians(rx), 0.0, math.radians(rz))
            smooth_obj(spk)
            spk.data.materials.append(hair_mat)
            spk.parent = root

    for ex in (-0.065, 0.065):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(ex, -0.155, 1.71))
        eye = bpy.context.active_object
        eye.scale = (0.052, 0.025, 0.020)
        eye.data.materials.append(eye_mat)
        eye.parent = root

    for lx, rx in ((-0.15, -8), (0.16, 10)):
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.075, radius2=0.115, depth=0.86, location=(lx, 0.0, 0.43))
        leg = bpy.context.active_object
        leg.rotation_euler = (math.radians(rx), 0.0, 0.0)
        smooth_obj(leg)
        leg.data.materials.append(pant_mat)
        leg.parent = root

    arm_pivot = bpy.data.objects.new("HeroArmPivot", None)
    bpy.context.collection.objects.link(arm_pivot)
    arm_pivot.parent = root
    arm_pivot.location = (0.34, 0.0, 1.40)

    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.07, depth=0.58, location=(0.04, -0.22, -0.10))
    arm = bpy.context.active_object
    arm.rotation_euler = (math.radians(65), 0.0, 0.0)
    smooth_obj(arm)
    arm.data.materials.append(cloak_mat)
    arm.parent = arm_pivot

    blade_len = 0.36 if mode == "broken_sword" else 0.92
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.06, radius2=0.008, depth=blade_len,
                                    location=(0.06, -0.46 - blade_len * 0.45, 0.04))
    blade = bpy.context.active_object
    blade.rotation_euler = (math.radians(90), 0.0, 0.0)
    blade.scale = (0.55, 1.35, 1.0)
    smooth_obj(blade)
    blade.data.materials.append(blade_mat)
    blade.parent = arm_pivot

    if mode in ("slash", "wolf_battle", "suho_duel"):
        # Razor-thin sleek blade energy trail ribbon cleanly in front of sword arm (never blocking chest)
        arc_mat = make_material("SlashTrail", eye_color, emission_color=eye_color, emission_strength=4.8)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.45, -0.78, 1.15))
        trail = bpy.context.active_object
        trail.scale = (0.04, 1.15, 0.055)
        trail.rotation_euler = (math.radians(35), math.radians(-18), math.radians(28))
        trail.data.materials.append(arc_mat)
        trail.parent = root

        arm_pivot.rotation_euler = (math.radians(-42), math.radians(-15), math.radians(25))
        arm_pivot.keyframe_insert(data_path="rotation_euler", frame=1)
        arm_pivot.rotation_euler = (math.radians(52), math.radians(20), math.radians(-35))
        arm_pivot.keyframe_insert(data_path="rotation_euler", frame=max(8, n_frames // 2))
        arm_pivot.rotation_euler = (math.radians(-18), 0.0, math.radians(15))
        arm_pivot.keyframe_insert(data_path="rotation_euler", frame=n_frames)

        root.keyframe_insert(data_path="location", frame=1)
        root.location = (location[0] + 0.42, location[1] + 0.65, location[2] + 0.10)
        root.keyframe_insert(data_path="location", frame=n_frames)
    elif mode == "stairs":
        root.keyframe_insert(data_path="location", frame=1)
        root.location = (location[0], location[1] + 2.6, location[2] - 1.08)
        root.keyframe_insert(data_path="location", frame=n_frames)
    else:
        root.keyframe_insert(data_path="location", frame=1)
        root.location = (location[0], location[1] + 0.08, location[2] + 0.04)
        root.keyframe_insert(data_path="location", frame=max(4, n_frames // 2))
        root.location = location
        root.keyframe_insert(data_path="location", frame=n_frames)

    return root


def build_shadow_brocky(location=(-1.40, 2.85, 0.0), n_frames=96):
    """Build towering colossal Shadow Beast Brocky with glowing cyan shadow ribs & horned fangs."""
    shad_mat = make_material("BrockyObsidian", (0.008, 0.012, 0.024, 1.0), roughness=0.30, metallic=0.45,
        emission_color=(0.04, 0.16, 0.45, 1.0), emission_strength=0.22)
    rib_mat = make_material("BrockyCyanGlow", (0.18, 0.90, 1.0, 1.0),
        emission_color=(0.18, 0.90, 1.0, 1.0), emission_strength=8.5)
    broot = bpy.data.objects.new("ShadowBrockyRoot", None)
    bpy.context.collection.objects.link(broot)
    broot.location = location
    broot.rotation_euler = (0.0, 0.0, math.radians(-22))

    # Massive beast hulk torso + shoulder armor
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.34, radius2=0.52, depth=1.35, location=(0, 0, 1.55))
    torso = bpy.context.active_object
    torso.scale = (1.15, 0.72, 1.0)
    smooth_obj(torso)
    torso.data.materials.append(shad_mat)
    torso.parent = broot

    for idx_r, rz in enumerate((1.28, 1.56, 1.84)):
        r_scale = 0.88 + idx_r * 0.14
        bpy.ops.mesh.primitive_torus_add(major_radius=0.54 * r_scale, minor_radius=0.042, location=(0, -0.05, rz))
        rib = bpy.context.active_object
        rib.scale = (1.22, 0.82, 1.0)
        rib.data.materials.append(rib_mat)
        rib.parent = broot

    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.34, radius2=0.11, depth=0.78, location=(0, -0.30, 2.38))
    snout = bpy.context.active_object
    snout.rotation_euler = (math.radians(82), 0.0, 0.0)
    smooth_obj(snout)
    snout.data.materials.append(shad_mat)
    snout.parent = broot

    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.14, -0.54, 2.48))
        eye = bpy.context.active_object
        eye.scale = (0.085, 0.045, 0.032)
        eye.data.materials.append(rib_mat)
        eye.parent = broot
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.11, radius2=0.01, depth=0.45, location=(sx * 0.62, 0.05, 2.26))
        spike = bpy.context.active_object
        spike.rotation_euler = (0.0, sx * math.radians(28), 0.0)
        spike.data.materials.append(shad_mat)
        spike.parent = broot
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.15, radius2=0.22, depth=1.1, location=(sx * 0.30, 0.0, 0.55))
        leg = bpy.context.active_object
        smooth_obj(leg)
        leg.data.materials.append(shad_mat)
        leg.parent = broot

    broot.keyframe_insert(data_path="location", frame=1)
    broot.location = (location[0], location[1] - 0.35, location[2] + 0.15)
    broot.keyframe_insert(data_path="location", frame=n_frames)
    return broot


def build_crimson_demoness(location=(-1.05, 2.45, 0.0), n_frames=96):
    """Build horned silver-pink-haired Demon Noble emerging from crimson rift with a glowing red spear."""
    armor_mat = make_material("DemonessCrimsonArmor", (0.14, 0.02, 0.04, 1.0), roughness=0.25, metallic=0.45,
        emission_color=(0.35, 0.03, 0.08, 1.0), emission_strength=0.35)
    hair_mat = make_material("DemonessPinkHair", (0.94, 0.72, 0.84, 1.0), roughness=0.42,
        emission_color=(0.55, 0.25, 0.42, 1.0), emission_strength=0.25)
    skin_mat = make_material("DemonessSkin", (0.88, 0.78, 0.78, 1.0), roughness=0.55)
    spear_mat = make_material("CrimsonSpearGlow", (1.0, 0.14, 0.24, 1.0),
        emission_color=(1.0, 0.14, 0.24, 1.0), emission_strength=9.5)

    droot = bpy.data.objects.new("CrimsonDemonessRoot", None)
    bpy.context.collection.objects.link(droot)
    droot.location = location
    droot.rotation_euler = (0.0, 0.0, math.radians(-26))

    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.20, radius2=0.26, depth=0.72, location=(0, 0, 1.25))
    torso = bpy.context.active_object
    torso.scale = (1.0, 0.70, 1.0)
    smooth_obj(torso)
    torso.data.materials.append(armor_mat)
    torso.parent = droot

    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.52, radius2=0.24, depth=1.35, location=(0, 0.16, 0.85))
    cloak = bpy.context.active_object
    cloak.scale = (1.15, 0.36, 1.0)
    smooth_obj(cloak)
    cloak.data.materials.append(armor_mat)
    cloak.parent = droot

    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.075, depth=0.92, location=(sx * 0.13, 0.0, 0.46))
        leg = bpy.context.active_object
        smooth_obj(leg)
        leg.data.materials.append(armor_mat)
        leg.parent = droot

    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.19, location=(0, 0, 1.82))
    head = bpy.context.active_object
    smooth_obj(head)
    head.data.materials.append(skin_mat)
    head.parent = droot

    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.36, radius2=0.18, depth=0.85, location=(0, 0.16, 1.56))
    hair = bpy.context.active_object
    hair.scale = (1.05, 0.55, 1.0)
    smooth_obj(hair)
    hair.data.materials.append(hair_mat)
    hair.parent = droot

    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.07, -0.17, 1.84))
        eye = bpy.context.active_object
        eye.scale = (0.048, 0.025, 0.022)
        eye.data.materials.append(spear_mat)
        eye.parent = droot
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.045, radius2=0.006, depth=0.28, location=(sx * 0.15, -0.02, 2.02))
        horn = bpy.context.active_object
        horn.rotation_euler = (math.radians(-18), sx * math.radians(24), 0.0)
        horn.data.materials.append(armor_mat)
        horn.parent = droot

    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.025, depth=2.65, location=(0.40, -0.16, 1.35))
    shaft = bpy.context.active_object
    shaft.rotation_euler = (math.radians(-14), math.radians(-12), 0.0)
    shaft.data.materials.append(armor_mat)
    shaft.parent = droot
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.075, radius2=0.004, depth=0.48, location=(0.66, -0.48, 2.66))
    tip = bpy.context.active_object
    tip.rotation_euler = (math.radians(-14), math.radians(-12), 0.0)
    tip.data.materials.append(spear_mat)
    tip.parent = droot

    droot.keyframe_insert(data_path="location", frame=1)
    droot.location = (location[0] - 0.18, location[1] - 0.45, location[2] + 0.06)
    droot.keyframe_insert(data_path="location", frame=n_frames)
    return droot


def build_beru_companion(location=(-3.0, 1.45, 2.15), n_frames=96):
    """Build tiny floating chibi Shadow Ant Beru hovering above Suho's shoulder."""
    bmat = make_material("BeruShell", (0.03, 0.04, 0.08, 1.0), roughness=0.3,
                         emission_color=(0.12, 0.25, 0.65, 1.0), emission_strength=0.45)
    emat = make_material("BeruGlow", (0.30, 0.92, 1.0, 1.0), emission_color=(0.30, 0.92, 1.0, 1.0), emission_strength=8.5)
    beru = bpy.data.objects.new("ChibiBeru", None)
    bpy.context.collection.objects.link(beru)
    beru.location = location
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.17, location=(0, 0, 0))
    hd = bpy.context.active_object
    smooth_obj(hd)
    hd.data.materials.append(bmat)
    hd.parent = beru
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.07, -0.15, 0.02))
        ey = bpy.context.active_object
        ey.scale = (0.055, 0.03, 0.045)
        ey.data.materials.append(emat)
        ey.parent = beru
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.02, radius2=0.005, depth=0.22, location=(sx * 0.07, 0.05, 0.20))
        ant = bpy.context.active_object
        ant.rotation_euler = (math.radians(-20), sx * math.radians(18), 0.0)
        ant.data.materials.append(emat)
        ant.parent = beru
    beru.keyframe_insert(data_path="location", frame=1)
    beru.location = (location[0], location[1], location[2] + 0.18)
    beru.keyframe_insert(data_path="location", frame=max(4, n_frames // 2))
    beru.location = location
    beru.keyframe_insert(data_path="location", frame=n_frames)


def build_shadow_goblins(n_frames=96):
    """Build 3 dark-obsidian Shadow Goblin minions with glowing cyan-emerald eyes & horns emerging behind Suho."""
    shad_mat = make_material("ShadowGoblinMat", (0.015, 0.018, 0.032, 1.0), roughness=0.45,
                             emission_color=(0.04, 0.14, 0.28, 1.0), emission_strength=0.35)
    eye_mat = make_material("GoblinGlowEye", (0.20, 1.0, 0.85, 1.0),
                            emission_color=(0.20, 1.0, 0.85, 1.0), emission_strength=8.5)
    spots = [(-3.3, 2.35, 0.0), (-1.45, 2.75, 0.0), (-2.65, 3.35, 0.0)]
    for idx, (gx, gy, gz) in enumerate(spots):
        groot = bpy.data.objects.new(f"ShadowGoblin_{idx}", None)
        bpy.context.collection.objects.link(groot)
        groot.location = (gx, gy, gz - 0.5)
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.22, radius2=0.14, depth=0.72, location=(0, 0, 0.45))
        body = bpy.context.active_object
        smooth_obj(body)
        body.data.materials.append(shad_mat)
        body.parent = groot
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.16, location=(0, -0.02, 0.92))
        hd = bpy.context.active_object
        smooth_obj(hd)
        hd.data.materials.append(shad_mat)
        hd.parent = groot
        for ex in (-0.06, 0.06):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(ex, -0.15, 0.94))
            eye = bpy.context.active_object
            eye.scale = (0.048, 0.028, 0.022)
            eye.data.materials.append(eye_mat)
            eye.parent = groot
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.045, radius2=0.005, depth=0.20, location=(ex * 1.8, 0.02, 1.05))
            ear = bpy.context.active_object
            ear.rotation_euler = (math.radians(-15), math.radians(-35 if ex < 0 else 35), 0.0)
            ear.data.materials.append(shad_mat)
            ear.parent = groot
        groot.keyframe_insert(data_path="location", frame=1)
        groot.location = (gx, gy - 0.3, gz + 0.02)
        groot.keyframe_insert(data_path="location", frame=n_frames)


def build_stardust_demon(location=(-1.25, 3.55, 0.0), n_frames=96):
    """Build towering horned/wolf-jawed Stardust-empowered Mistborne Demon facing Suho with crimson eyes & greatsword."""
    skin_mat = make_material("DemonArmor", (0.14, 0.06, 0.22, 1.0), roughness=0.35, metallic=0.45,
                             emission_color=(0.28, 0.06, 0.45, 1.0), emission_strength=0.45)
    mane_mat = make_material("DemonMane", (0.78, 0.80, 0.92, 1.0), roughness=0.55)
    eye_mat = make_material("DemonCrimsonEye", (1.0, 0.16, 0.12, 1.0),
                            emission_color=(1.0, 0.16, 0.12, 1.0), emission_strength=9.5)
    sword_mat = make_material("DemonGreatsword", (0.04, 0.04, 0.07, 1.0), roughness=0.18, metallic=0.92,
                              emission_color=(0.75, 0.08, 0.16, 1.0), emission_strength=0.45)
    orb_mat = make_material("StardustOrb", (0.28, 0.88, 1.0, 1.0),
                            emission_color=(0.28, 0.88, 1.0, 1.0), emission_strength=6.5)

    droot = bpy.data.objects.new("StardustDemonRoot", None)
    bpy.context.collection.objects.link(droot)
    droot.location = location
    # Face left-forward toward foreground Suho & Camera!
    droot.rotation_euler = (0.0, 0.0, math.radians(-38.0))

    # Massive muscular chest + spiked pauldrons
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.28, radius2=0.46, depth=1.08, location=(0, 0, 1.52))
    chest = bpy.context.active_object
    chest.scale = (1.28, 0.78, 1.0)
    smooth_obj(chest)
    chest.data.materials.append(skin_mat)
    chest.parent = droot

    # Glowing swallowed Stardust core inside chest
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.14, location=(0, -0.28, 1.56))
    orb = bpy.context.active_object
    smooth_obj(orb)
    orb.data.materials.append(orb_mat)
    orb.parent = droot

    # Beast-jawed horned head + white silver mane tufts
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.26, radius2=0.08, depth=0.68, location=(0, -0.18, 2.32))
    snout = bpy.context.active_object
    snout.rotation_euler = (math.radians(82), 0.0, 0.0)
    smooth_obj(snout)
    snout.data.materials.append(skin_mat)
    snout.parent = droot

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.30, location=(0, 0.12, 2.40))
    mane = bpy.context.active_object
    mane.scale = (1.15, 1.0, 1.25)
    smooth_obj(mane)
    mane.data.materials.append(mane_mat)
    mane.parent = droot

    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.07, radius2=0.01, depth=0.52, location=(sx * 0.22, -0.05, 2.68))
        horn = bpy.context.active_object
        horn.rotation_euler = (math.radians(-22), sx * math.radians(24), 0.0)
        smooth_obj(horn)
        horn.data.materials.append(skin_mat)
        horn.parent = droot

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.11, -0.34, 2.38))
        eye = bpy.context.active_object
        eye.scale = (0.08, 0.04, 0.03)
        eye.data.materials.append(eye_mat)
        eye.parent = droot

        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.10, radius2=0.16, depth=1.05, location=(sx * 0.22, 0.0, 0.52))
        leg = bpy.context.active_object
        smooth_obj(leg)
        leg.data.materials.append(skin_mat)
        leg.parent = droot

    # Colossal Black Greatsword
    arm = bpy.data.objects.new("DemonSwordArm", None)
    bpy.context.collection.objects.link(arm)
    arm.parent = droot
    arm.location = (0.55, 0.0, 1.85)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.06, -0.78, -0.25))
    gs = bpy.context.active_object
    gs.scale = (0.07, 1.85, 0.28)
    gs.rotation_euler = (math.radians(-28), 0.0, 0.0)
    gs.data.materials.append(sword_mat)
    gs.parent = arm

    arm.rotation_euler = (math.radians(-35), 0.0, math.radians(25))
    arm.keyframe_insert(data_path="rotation_euler", frame=1)
    arm.rotation_euler = (math.radians(48), math.radians(15), math.radians(-22))
    arm.keyframe_insert(data_path="rotation_euler", frame=n_frames)

    droot.keyframe_insert(data_path="location", frame=1)
    droot.location = (location[0] - 0.35, location[1] - 0.55, location[2] + 0.05)
    droot.keyframe_insert(data_path="location", frame=n_frames)
    return droot


def build_wolf_pack(n_frames=96):
    fur_mat = make_material("RaikanFur", (0.48, 0.05, 0.05, 1.0), roughness=0.40,
                            emission_color=(0.38, 0.04, 0.04, 1.0), emission_strength=0.65)
    fang_mat = make_material("SteelFang", (0.88, 0.92, 1.0, 1.0), roughness=0.1, metallic=0.95)
    eye_mat = make_material("WolfEye", (1.0, 0.32, 0.05, 1.0),
                            emission_color=(1.0, 0.28, 0.05, 1.0), emission_strength=8.5)

    wolves_specs = [
        ((-0.95, 2.85, 0.15), (-1.45, 2.05, 0.40), 125.0),
        ((-2.15, 4.10, 0.0), (-1.85, 3.05, 0.25), -145.0),
    ]
    for idx, (p0, p1, yaw) in enumerate(wolves_specs):
        wroot = bpy.data.objects.new(f"Wolf_{idx}", None)
        bpy.context.collection.objects.link(wroot)
        wroot.location = p0
        wroot.rotation_euler = (math.radians(-10), 0.0, math.radians(yaw))

        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.38, location=(0, 0, 0.68))
        body = bpy.context.active_object
        body.scale = (0.72, 1.65, 0.78)
        smooth_obj(body)
        body.data.materials.append(fur_mat)
        body.parent = wroot

        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.25, radius2=0.07, depth=0.62, location=(0, -0.78, 0.80))
        snout = bpy.context.active_object
        snout.rotation_euler = (math.radians(82), 0.0, 0.0)
        smooth_obj(snout)
        snout.data.materials.append(fur_mat)
        snout.parent = wroot

        for lx in (-0.22, 0.22):
            for ly, ang in ((-0.48, -22), (0.48, 24)):
                bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.065, depth=0.62, location=(lx, ly, 0.34))
                lg = bpy.context.active_object
                lg.rotation_euler = (math.radians(ang), 0.0, 0.0)
                smooth_obj(lg)
                lg.data.materials.append(fur_mat)
                lg.parent = wroot

        for side in (-1, 1):
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.042, radius2=0.005, depth=0.22,
                                            location=(side * 0.11, -0.94, 0.68))
            fang = bpy.context.active_object
            fang.rotation_euler = (math.radians(170), 0.0, 0.0)
            smooth_obj(fang)
            fang.data.materials.append(fang_mat)
            fang.parent = wroot
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side * 0.10, -0.66, 0.90))
            eye = bpy.context.active_object
            eye.scale = (0.06, 0.04, 0.03)
            eye.data.materials.append(eye_mat)
            eye.parent = wroot

        wroot.keyframe_insert(data_path="location", frame=1)
        wroot.location = p1
        wroot.rotation_euler = (math.radians(14), 0.0, math.radians(yaw))
        wroot.keyframe_insert(data_path="location", frame=n_frames)


def build_kasaka_serpent(location=(-2.1, 4.6, 0.0), n_frames=96):
    scale_mat = make_material("KasakaBlueScales", (0.04, 0.16, 0.48, 1.0), roughness=0.16, metallic=0.60,
                              emission_color=(0.05, 0.24, 0.72, 1.0), emission_strength=0.75)
    belly_mat = make_material("KasakaBelly", (0.14, 0.50, 0.92, 1.0), roughness=0.22, metallic=0.35,
                              emission_color=(0.12, 0.50, 0.95, 1.0), emission_strength=0.95)
    fang_mat = make_material("KasakaVenomFang", (0.80, 0.96, 1.0, 1.0), roughness=0.08,
                             emission_color=(0.25, 0.90, 1.0, 1.0), emission_strength=4.5)
    eye_mat = make_material("KasakaAmberEye", (1.0, 0.44, 0.06, 1.0),
                            emission_color=(1.0, 0.42, 0.06, 1.0), emission_strength=10.5)

    kroot = bpy.data.objects.new("KasakaRoot", None)
    bpy.context.collection.objects.link(kroot)
    kroot.location = location

    segs = 22
    for i in range(segs):
        t = i / (segs - 1)
        sx = math.sin(t * math.pi * 2.1) * (0.95 - 0.52 * t)
        sy = math.cos(t * math.pi * 1.4) * 0.65
        sz = 0.22 + t * 2.55
        rad = 0.46 * (1.0 - 0.30 * t) + (0.24 if 0.65 < t < 0.92 else 0.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=rad, location=(sx, sy, sz))
        seg = bpy.context.active_object
        seg.scale = (1.16 if t > 0.70 else 1.0, 0.85, 1.12)
        smooth_obj(seg)
        seg.data.materials.append(scale_mat if i % 2 == 0 else belly_mat)
        seg.parent = kroot

    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.62, radius2=0.26, depth=1.18, location=(0.04, -0.58, 2.86))
    head = bpy.context.active_object
    head.rotation_euler = (math.radians(105), 0.0, 0.0)
    head.scale = (1.18, 0.82, 1.0)
    smooth_obj(head)
    head.data.materials.append(scale_mat)
    head.parent = kroot

    for side in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.075, radius2=0.008, depth=0.52,
                                        location=(side * 0.21, -0.98, 2.56))
        fang = bpy.context.active_object
        fang.rotation_euler = (math.radians(190), side * math.radians(8), 0.0)
        smooth_obj(fang)
        fang.data.materials.append(fang_mat)
        fang.parent = kroot
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side * 0.28, -0.62, 3.04))
        eye = bpy.context.active_object
        eye.scale = (0.12, 0.08, 0.055)
        eye.data.materials.append(eye_mat)
        eye.parent = kroot

    kroot.keyframe_insert(data_path="location", frame=1)
    kroot.location = (location[0], location[1] - 0.45, location[2] + 0.06)
    kroot.keyframe_insert(data_path="location", frame=n_frames)
    return kroot


def add_3d_hud_text(text_str, pal, location=(-1.85, 2.1, 3.50), scale=0.17):
    """Create crisp native 3D extruded luminous HUD text with a dark contrasting backplate."""
    if not text_str:
        return None
    bpy.ops.object.text_add(location=location, rotation=(math.radians(90), 0.0, 0.0))
    txt = bpy.context.active_object
    txt.data.body = str(text_str)
    txt.data.align_x = "CENTER"
    txt.data.extrude = 0.03
    txt.data.bevel_depth = 0.008
    txt.scale = (scale, scale, scale)
    tmat = make_material("HudNeonText", pal["accent"], emission_color=pal["accent"], emission_strength=4.6)
    txt.data.materials.append(tmat)

    # Opaque dark contrasting backplate behind HUD letters for razor-sharp contrast & zero alpha overhead
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(location[0], location[1] + 0.08, location[2] + 0.06))
    plate = bpy.context.active_object
    plate.rotation_euler = (math.radians(90), 0.0, 0.0)
    plate.scale = (max(1.8, len(str(text_str)) * scale * 0.68), scale * 1.9, 1.0)
    pmat = make_material("HudPlateBg", (0.008, 0.012, 0.025, 1.0), roughness=0.95)
    plate.data.materials.append(pmat)
    return txt


def build_projected_panel_monolith(panel_path, layout, pal, n_frames):
    """
    Build a HDR-balanced 3D holographic frame displaying the clean-cropped manga panel in 3D space.
    Uses gamma curve + emission 0.80 (below Glare threshold) so artwork pops vividly without blinding white bloom,
    plus gentle UV Ken Burns push keyframes.
    """
    if not panel_path or not os.path.exists(panel_path):
        return None

    img = bpy.data.images.load(str(panel_path), check_existing=True)
    pw, ph = img.size[0], img.size[1]
    if pw <= 0 or ph <= 0:
        pw, ph = 800, 1000
    aspect = pw / float(ph)

    if layout == "panel_scroll" or aspect < 0.60:
        disp_w = 3.45 if layout == "split_action" else 4.35
        disp_h = disp_w / max(0.22, aspect)
        center_x = 1.65 if layout == "split_action" else 0.0
        center_y = 2.45
        z_start = max(1.9, disp_h * 0.5 - 1.25)
        z_end = min(1.9, -disp_h * 0.5 + 4.15)
        if z_start < z_end:
            z_mid = (z_start + z_end) * 0.5
            z_start = z_mid
            z_end = z_mid
    elif layout == "floating_cinema":
        disp_h = 3.85
        disp_w = min(6.4, disp_h * aspect)
        if disp_w < disp_h * aspect:
            disp_h = disp_w / aspect
        center_x = 0.0
        center_y = 2.15
        z_start = 2.10
        z_end = 2.10
    else:  # split_action
        disp_h = 3.75
        disp_w = min(4.35, disp_h * aspect)
        if disp_w < disp_h * aspect:
            disp_h = disp_w / aspect
        center_x = 1.62
        center_y = 2.25
        z_start = 2.10
        z_end = 2.10

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(center_x, center_y, z_start))
    plane = bpy.context.active_object
    plane.rotation_euler = (math.radians(90), 0.0, math.radians(-8 if layout == "split_action" else 0))
    plane.scale = (disp_w, disp_h, 1.0)

    pmat = bpy.data.materials.new("PanelHoloMat")
    pmat.use_nodes = True
    nodes = pmat.node_tree.nodes
    links = pmat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"

    coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    links.new(coord.outputs["UV"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], tex.inputs["Vector"])

    # Gentle Ken Burns zoom inside UV space on floating/split cards
    mapping.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    mapping.inputs["Scale"].keyframe_insert(data_path="default_value", frame=1)
    mapping.inputs["Scale"].default_value = (1.045, 1.045, 1.0)
    mapping.inputs["Scale"].keyframe_insert(data_path="default_value", frame=n_frames)
    mapping.inputs["Location"].default_value = (0.0, 0.0, 0.0)
    mapping.inputs["Location"].keyframe_insert(data_path="default_value", frame=1)
    mapping.inputs["Location"].default_value = (-0.022, -0.022, 0.0)
    mapping.inputs["Location"].keyframe_insert(data_path="default_value", frame=n_frames)

    gamma = nodes.new("ShaderNodeGamma")
    gamma.inputs["Gamma"].default_value = 1.20
    links.new(tex.outputs["Color"], gamma.inputs["Color"])

    if bsdf:
        links.new(gamma.outputs["Color"], bsdf.inputs["Base Color"])
        em_sock = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if em_sock:
            links.new(gamma.outputs["Color"], em_sock)
        # Keep panel emission below 0.95 glare threshold -> crisp darks & ink lines!
        set_bsdf_input(bsdf, ["Emission Strength"], 0.80)
        set_bsdf_input(bsdf, ["Roughness"], 0.16)
    plane.data.materials.append(pmat)

    if abs(z_start - z_end) < 0.05:
        frame_mat = make_material("PanelTrim", pal["accent"], emission_color=pal["accent"], emission_strength=2.8)
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(center_x, center_y + 0.04, z_start))
        backer = bpy.context.active_object
        backer.rotation_euler = plane.rotation_euler
        backer.scale = (disp_w + 0.11, disp_h + 0.11, 1.0)
        backer.data.materials.append(frame_mat)
    else:
        plane.keyframe_insert(data_path="location", frame=1)
        plane.location = (center_x, center_y, z_start + 1.45)
        plane.keyframe_insert(data_path="location", frame=n_frames)

    return plane


def setup_animated_camera(scene, motion, layout, n_frames, extra):
    is_split = (layout == "split_action")
    target_x = 0.05 if is_split else 0.0

    target = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(target)
    target.location = (target_x, 2.35, 1.95)

    bpy.ops.object.camera_add(location=(target_x, -5.2, 2.15))
    cam = bpy.context.active_object
    cam.data.lens = 34.0
    scene.camera = cam

    trk = cam.constraints.new(type="TRACK_TO")
    trk.target = target
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"

    if extra.get("single_frame"):
        cam.location = (-0.40, -5.10, 1.45)
        target.location = (-0.15, 2.8, 1.95)
        return cam

    if motion == "dolly_in":
        cam.location = (target_x - 0.15, -5.65, 2.15)
        cam.keyframe_insert(data_path="location", frame=1)
        cam.location = (target_x + 0.10, -4.45, 2.05)
        cam.keyframe_insert(data_path="location", frame=n_frames)
    elif motion == "orbit_left":
        cam.location = (target_x + 0.95, -5.25, 2.20)
        cam.keyframe_insert(data_path="location", frame=1)
        cam.location = (target_x - 0.95, -4.85, 2.00)
        cam.keyframe_insert(data_path="location", frame=n_frames)
    elif motion == "orbit_right":
        cam.location = (target_x - 0.95, -5.25, 2.00)
        cam.keyframe_insert(data_path="location", frame=1)
        cam.location = (target_x + 0.95, -4.85, 2.20)
        cam.keyframe_insert(data_path="location", frame=n_frames)
    elif motion == "stairs_descend":
        cam.location = (-0.65, -5.15, 2.75)
        cam.keyframe_insert(data_path="location", frame=1)
        target.keyframe_insert(data_path="location", frame=1)
        cam.location = (-0.25, -3.55, 1.65)
        cam.keyframe_insert(data_path="location", frame=n_frames)
        target.location = (target_x, 3.2, 1.25)
        target.keyframe_insert(data_path="location", frame=n_frames)
    elif motion == "tactical_overhead":
        # Arena-style high-angle overhead tactical sweep clarifying fighter positions & spacing
        cam.location = (target_x - 1.25, -4.15, 4.65)
        cam.keyframe_insert(data_path="location", frame=1)
        target.location = (target_x - 0.85, 2.25, 1.45)
        target.keyframe_insert(data_path="location", frame=1)
        cam.location = (target_x + 0.45, -4.45, 3.80)
        cam.keyframe_insert(data_path="location", frame=n_frames)
        target.location = (target_x - 0.45, 2.55, 1.55)
        target.keyframe_insert(data_path="location", frame=n_frames)
    elif motion == "low_angle_tower":
        cam.location = (target_x - 0.55, -5.35, 1.20)
        cam.keyframe_insert(data_path="location", frame=1)
        target.location = (target_x - 0.20, 3.0, 2.05)
        target.keyframe_insert(data_path="location", frame=1)
        cam.location = (target_x + 0.30, -4.60, 1.50)
        cam.keyframe_insert(data_path="location", frame=n_frames)
        target.location = (target_x - 0.25, 3.2, 2.35)
        target.keyframe_insert(data_path="location", frame=n_frames)
    elif motion == "impact_shake":
        rng = random.Random(77)
        step = max(2, n_frames // 14)
        for fr in range(1, n_frames + 1, step):
            cam.location = (
                target_x + rng.uniform(-0.16, 0.16),
                -5.05 + rng.uniform(-0.12, 0.12),
                2.05 + rng.uniform(-0.14, 0.14),
            )
            cam.keyframe_insert(data_path="location", frame=fr)
    else:
        cam.location = (target_x - 0.85, -5.45, 1.85)
        cam.keyframe_insert(data_path="location", frame=1)
        cam.location = (target_x + 0.65, -4.55, 2.25)
        cam.keyframe_insert(data_path="location", frame=n_frames)

    return cam


def render_single_shot(shot, frames_root, fmt, jpeg_quality):
    shot = dict(shot)
    shot["_render_format"] = fmt
    shot["_jpeg_quality"] = jpeg_quality
    n_frames = 1 if (shot.get("extra") or {}).get("single_frame") else max(
        12, int(round(float(shot.get("duration_sec", 4.0)) * int(shot.get("fps", 24))))
    )

    scene, pal = clear_scene(shot)
    setup_lighting(pal)
    env_name = shot.get("environment", "dungeon_wolves")
    build_environment(env_name, pal, n_frames)

    preset = shot.get("action_preset", "monolith_lore")
    layout = shot.get("panel_layout", "split_action")
    extra = shot.get("extra") or {}
    suit = extra.get("suit", "shadow")

    if preset == "wolf_battle":
        build_hunter_hero(location=(-2.55, 1.05, 0.0), yaw_deg=32.0, n_frames=n_frames, mode="wolf_battle", suit=suit)
        build_wolf_pack(n_frames=n_frames)
    elif preset == "jinwoo_slash":
        build_hunter_hero(location=(-2.40, 1.35, 0.12), yaw_deg=36.0, n_frames=n_frames, mode="slash", suit=suit)
        build_wolf_pack(n_frames=n_frames)
    elif preset == "suho_arise":
        build_hunter_hero(location=(-2.35, 1.25, 0.0), yaw_deg=20.0, n_frames=n_frames, mode="idle", suit=suit)
        build_shadow_goblins(n_frames=n_frames)
    elif preset == "demon_boss":
        build_hunter_hero(location=(-2.55, 0.75, 0.0), yaw_deg=26.0, n_frames=n_frames, mode="suho_duel", suit=suit)
        build_stardust_demon(location=(-1.15, 3.65, 0.0), n_frames=n_frames)
    elif preset == "system_hud":
        build_hunter_hero(location=(-2.10, 1.55, 0.0), yaw_deg=18.0, n_frames=n_frames, mode="idle", suit=suit)
    elif preset == "stairs_walk":
        build_hunter_hero(location=(-1.75, -0.35, 0.45), yaw_deg=10.0, n_frames=n_frames, mode="stairs", suit=suit)
    elif preset == "brocky_arise":
        build_hunter_hero(location=(-2.55, 1.05, 0.0), yaw_deg=24.0, n_frames=n_frames, mode="suho_duel", suit=suit)
        build_beru_companion(location=(-3.05, 1.25, 2.15), n_frames=n_frames)
        build_shadow_brocky(location=(-1.25, 2.95, 0.0), n_frames=n_frames)
    elif preset == "crimson_rift":
        build_hunter_hero(location=(-2.55, 0.95, 0.0), yaw_deg=24.0, n_frames=n_frames, mode="suho_duel", suit=suit)
        build_crimson_demoness(location=(-1.05, 2.45, 0.0), n_frames=n_frames)
    elif preset == "kasaka_boss":
        build_hunter_hero(location=(-2.35, 0.65, 0.0), yaw_deg=26.0, n_frames=n_frames, mode="broken_sword", suit=suit)
        build_kasaka_serpent(location=(-1.25, 3.95, 0.0), n_frames=n_frames)
    elif preset == "suho_duel":
        build_hunter_hero(location=(-2.45, 1.05, 0.0), yaw_deg=32.0, n_frames=n_frames, mode="suho_duel", suit=suit)
    else:
        build_hunter_hero(location=(-2.30, 1.35, 0.0), yaw_deg=30.0, n_frames=n_frames, mode="idle", suit=suit)

    build_projected_panel_monolith(shot.get("panel_path"), layout, pal, n_frames)

    if shot.get("hud_title"):
        hud_x = -1.75 if layout == "split_action" else 0.0
        hud_z = 2.95 if shot.get("camera_motion") == "tactical_overhead" else (3.72 if layout != "split_action" else 3.48)
        add_3d_hud_text(shot["hud_title"], pal, location=(hud_x, 2.1, hud_z), scale=0.165)

    setup_animated_camera(scene, shot.get("camera_motion", "dolly_in"), layout, n_frames, extra)

    out_dir = Path(frames_root) / shot["shot_id"]
    out_dir.mkdir(parents=True, exist_ok=True)
    scene.frame_start = 1
    scene.frame_end = n_frames
    scene.render.filepath = str(out_dir / "f_")

    print(f"[BLENDER] Rendering {shot['shot_id']} ({n_frames} frames @ {scene.render.resolution_x}x{scene.render.resolution_y})...", flush=True)
    bpy.ops.render.render(animation=True)
    print(f"[BLENDER] Finished {shot['shot_id']}", flush=True)


def main():
    argv = sys.argv
    if "--" not in argv:
        raise RuntimeError("Missing '-- <manifest.json>' argument")
    manifest_path = Path(argv[argv.index("--") + 1])
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    frames_root = data["frames_root"]
    fmt = data.get("render_format", "JPEG")
    qual = int(data.get("jpeg_quality", 95))
    for shot in data.get("shots", []):
        render_single_shot(shot, frames_root, fmt, qual)


if __name__ == "__main__":
    main()
'''
