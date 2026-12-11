"""
pipeline/blender_3d_engine.py — Headless Blender 4.5+ EEVEE Next 3D Scene Engine.

Generates true 3D anime/manhwa recap diorama shots using local Blender (EEVEE Next):
  - Procedural 3D Dungeon environments (Hapjeong subway platform with lit rib arches,
    endless mossy stairs, flooded swamp cavern, holographic System chamber)
  - Smooth-shaded 3D Hero (Sung Jinwoo + spiked hair + glowing cyan eyes + sword/broken stub
    & slash aura), 4-legged Steel-Fanged Lycan/Raikan wolves, and coiled Giant Kasaka Boss
  - Native 3D emissive Typography ([STATUS: LVL 15], [WOLF SLAYER], [KASAKA])
  - Auto-cropped white-margin-free 3D holographic Manga Panel projection with neon frame,
    smooth tall-panel vertical scroll rig, compositor FOG_GLOW bloom, & drifting mana embers.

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
    environment: str = "dungeon_wolves"       # dungeon_wolves | system_hologram | subway_stairs | swamp_boss | panel_sanctuary
    mood: str = "cyan_system"                 # crimson_danger | cyan_system | abyss_blue | emerald_title | amber_flashback | violet_boss
    camera_motion: str = "dolly_in"           # dolly_in | orbit_left | orbit_right | stairs_descend | impact_shake | low_angle_tower | hero_sweep
    action_preset: str = "monolith_lore"      # wolf_battle | jinwoo_slash | system_hud | stairs_walk | kasaka_boss | monolith_lore
    panel_path: str | None = None
    panel_layout: str = "split_action"        # floating_cinema | panel_scroll | split_action
    hud_title: str = ""
    fps: int = 24
    width: int = 1920
    height: int = 1080
    samples: int = 8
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


def crop_panel_margins(src_path: str | Path, out_dir: str | Path, pad: int = 4) -> Path:
    """
    Trim solid pure-white/near-white or outer webtoon gutters off panel top/bottom/sides
    so 3D holographic screens don't blast distracting white border slabs in dark dungeons.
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
        # Detect content bounding box vs pure white canvas (255, 255, 255)
        white_bg = Image.new("RGB", (w, h), (255, 255, 255))
        diff = ImageChops.difference(rgb, white_bg)
        # Boost tolerance by masking values below ~14/255 as blank
        lut = [0 if i < 16 else 255 for i in range(256)]
        mask = diff.convert("L").point(lut)
        bbox = mask.getbbox()
        if bbox:
            x0, y0, x1, y1 = bbox
            x0 = max(0, x0 - pad)
            y0 = max(0, y0 - pad)
            x1 = min(w, x1 + pad)
            y1 = min(h, y1 + pad)
            # Only apply trim if meaningful image remains (>= 35% height and >= 120px)
            if (x1 - x0) >= 120 and (y1 - y0) >= max(120, int(h * 0.30)):
                rgb = rgb.crop((x0, y0, x1, y1))

        # Also trim bottom/top solid white/black strip rows via simple row luminance check
        px = rgb.load()
        cw, ch = rgb.size
        top = 0
        while top < int(ch * 0.45):
            sample = [px[x, top] for x in range(0, cw, max(1, cw // 24))]
            if all(r > 240 and g > 240 and b > 240 for r, g, b in sample):
                top += 2
            else:
                break
        bot = ch - 1
        while bot > top + max(120, int(ch * 0.35)):
            sample = [px[x, bot] for x in range(0, cw, max(1, cw // 24))]
            if all(r > 240 and g > 240 and b > 240 for r, g, b in sample):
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
    jpeg_quality: int = 96,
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
        "-preset", "medium",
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
    chunk_size: int = 3,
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
        print(f"  [3D Chunk] Encoded {min(i + step, len(pending_shots))}/{len(pending_shots)} pending shots cleanly.", flush=True)

    return out_clips


def render_thumbnail_frame(
    out_png: str | Path,
    *,
    panel_path: str | Path | None = None,
    hud_title: str = "",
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
        environment="swamp_boss",
        mood="violet_boss",
        camera_motion="low_angle_tower",
        action_preset="kasaka_boss",
        panel_path=str(panel_path) if panel_path else None,
        panel_layout="split_action",
        hud_title=hud_title,
        fps=12,
        width=1280,
        height=720,
        samples=12,
        extra={"single_frame": True},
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
        "bg": (0.045, 0.014, 0.024, 1.0),
        "key": (1.0, 0.24, 0.18),
        "rim": (0.20, 0.78, 1.0),
        "accent": (1.0, 0.22, 0.16, 1.0),
    },
    "cyan_system": {
        "bg": (0.015, 0.036, 0.072, 1.0),
        "key": (0.18, 0.82, 1.0),
        "rim": (0.45, 0.55, 1.0),
        "accent": (0.15, 0.88, 1.0, 1.0),
    },
    "abyss_blue": {
        "bg": (0.012, 0.028, 0.056, 1.0),
        "key": (0.24, 0.62, 0.95),
        "rim": (0.16, 0.95, 0.72),
        "accent": (0.18, 0.74, 1.0, 1.0),
    },
    "emerald_title": {
        "bg": (0.012, 0.040, 0.032, 1.0),
        "key": (0.18, 0.94, 0.58),
        "rim": (0.18, 0.70, 1.0),
        "accent": (0.20, 1.0, 0.64, 1.0),
    },
    "amber_flashback": {
        "bg": (0.038, 0.026, 0.016, 1.0),
        "key": (1.0, 0.72, 0.28),
        "rim": (0.38, 0.60, 0.98),
        "accent": (1.0, 0.66, 0.20, 1.0),
    },
    "violet_boss": {
        "bg": (0.028, 0.015, 0.058, 1.0),
        "key": (0.62, 0.30, 1.0),
        "rim": (1.0, 0.48, 0.12),
        "accent": (0.28, 0.85, 1.0, 1.0),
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
    scene.eevee.taa_render_samples = int(shot.get("samples", 8))
    scene.render.resolution_x = int(shot.get("width", 1920))
    scene.render.resolution_y = int(shot.get("height", 1080))
    scene.render.resolution_percentage = 100
    scene.render.fps = int(shot.get("fps", 24))

    fmt = shot.get("_render_format", "JPEG").upper()
    if fmt == "PNG":
        scene.render.image_settings.file_format = "PNG"
    else:
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.quality = int(shot.get("_jpeg_quality", 96))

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
        bg.inputs[1].default_value = 1.25

    # Compositor Fog Glow bloom (GPU accelerated when available in Blender 4.2+)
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
        glare.quality = "MEDIUM"
        glare.threshold = 0.85
        glare.size = 7
        glare.mix = 0.0
        tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], comp.inputs["Image"])

    return scene, pal


def setup_lighting(pal):
    # Hero key light illuminating characters & ground cleanly
    bpy.ops.object.light_add(type="AREA", location=(-3.2, -4.5, 4.8))
    key = bpy.context.active_object
    key.data.energy = 450.0
    key.data.color = pal["key"]
    key.data.size = 4.2
    key.rotation_euler = (math.radians(52), 0.0, math.radians(-22))

    # Dramatic rim/backlight highlighting silhouettes & deep dungeon arches
    bpy.ops.object.light_add(type="AREA", location=(-1.8, 6.2, 4.4))
    rim = bpy.context.active_object
    rim.data.energy = 650.0
    rim.data.color = pal["rim"]
    rim.data.size = 4.5
    rim.rotation_euler = (math.radians(-68), 0.0, math.radians(170))

    # Soft fill so shadow faces retain blue/stone texture detail
    bpy.ops.object.light_add(type="POINT", location=(-2.0, -1.5, 2.5))
    fill = bpy.context.active_object
    fill.data.energy = 140.0
    fill.data.color = (0.72, 0.85, 1.0)

    bpy.ops.object.light_add(type="SUN", location=(0, 0, 12))
    sun = bpy.context.active_object
    sun.data.energy = 1.35
    sun.data.color = (0.78, 0.88, 1.0)
    sun.rotation_euler = (math.radians(40), math.radians(15), 0.0)


def build_environment(env_name, pal, n_frames):
    # Ground Plane with reflective wet dungeon sheen
    bpy.ops.mesh.primitive_plane_add(size=70.0, location=(0.0, 6.0, 0.0))
    floor = bpy.context.active_object
    if env_name == "swamp_boss":
        fmat = make_material(
            "SwampWater", (0.015, 0.048, 0.095, 1.0), roughness=0.06, metallic=0.45,
            emission_color=(0.04, 0.18, 0.34, 1.0), emission_strength=0.35,
        )
    elif env_name == "system_hologram":
        fmat = make_material("VoidMirror", (0.012, 0.022, 0.045, 1.0), roughness=0.08, metallic=0.65)
    else:
        fmat = make_material(
            "DungeonStone", (0.032, 0.038, 0.056, 1.0), roughness=0.20, metallic=0.22,
            emission_color=(pal["accent"][0]*0.06, pal["accent"][1]*0.06, pal["accent"][2]*0.09, 1.0),
            emission_strength=0.18,
        )
    floor.data.materials.append(fmat)

    # Distant glowing subway horizon backdrop wall so depth never drops into dead black
    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 15.5, 4.0))
    back_wall = bpy.context.active_object
    back_wall.rotation_euler = (math.radians(90), 0.0, 0.0)
    bmat = make_material(
        "HorizonGlow", (0.02, 0.03, 0.06, 1.0), roughness=0.9,
        emission_color=(pal["accent"][0]*0.25, pal["accent"][1]*0.25, pal["accent"][2]*0.32, 1.0),
        emission_strength=0.65,
    )
    back_wall.data.materials.append(bmat)

    pillar_mat = make_material("ConcretePillar", (0.06, 0.07, 0.095, 1.0), roughness=0.62, metallic=0.1)
    rune_mat = make_material("ManaRuneGlow", pal["accent"], roughness=0.2,
                             emission_color=pal["accent"], emission_strength=3.6)

    if env_name in ("dungeon_wolves", "swamp_boss", "panel_sanctuary"):
        # Subway columns & illuminated station ceiling panels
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

        # Ceiling beam ribs + overhead subway fluorescent strips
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

        # Subtle glowing arcane ground rune beneath foreground hero
        bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.025, location=(-2.0, 1.7, 0.04))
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

            if st % 4 == 0:
                for side in (-1, 1):
                    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.8 + side * 2.55, y_pos, z_pos + 2.3))
                    wall_p = bpy.context.active_object
                    wall_p.scale = (0.45, 0.5, 4.8)
                    wall_p.data.materials.append(pillar_mat)

    if env_name == "system_hologram":
        ring_mat = make_material("ArcaneRing", (0.14, 0.88, 1.0, 1.0), roughness=0.1,
                                 emission_color=(0.14, 0.88, 1.0, 1.0), emission_strength=4.5)
        for r_idx, rad in enumerate((3.2, 2.25)):
            bpy.ops.mesh.primitive_torus_add(
                major_radius=rad, minor_radius=0.03,
                location=(-1.4, 2.2, 0.08 + r_idx * 0.05),
            )
            ring = bpy.context.active_object
            ring.data.materials.append(ring_mat)
            ring.rotation_euler = (0.0, 0.0, 0.0)
            ring.keyframe_insert(data_path="rotation_euler", frame=1)
            ring.rotation_euler = (0.0, 0.0, math.radians(120 * (1 if r_idx == 0 else -1)))
            ring.keyframe_insert(data_path="rotation_euler", frame=n_frames)

    # Drifting glowing 3D mana embers across the scene
    rng = random.Random(hash(env_name) & 0xFFFFFFFF)
    ember_mat = make_material("ManaEmber", pal["accent"], emission_color=pal["accent"], emission_strength=5.2)
    for _ in range(16):
        x0 = rng.uniform(-5.2, 3.2)
        y0 = rng.uniform(-1.0, 10.5)
        z0 = rng.uniform(0.25, 4.2)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(0.022, 0.055), location=(x0, y0, z0))
        em = bpy.context.active_object
        smooth_obj(em)
        em.data.materials.append(ember_mat)
        em.keyframe_insert(data_path="location", frame=1)
        em.location = (x0 + rng.uniform(-0.65, 0.65), y0 + rng.uniform(-0.5, 0.5), z0 + rng.uniform(0.6, 1.8))
        em.keyframe_insert(data_path="location", frame=n_frames)


def build_jinwoo_rig(location=(-2.1, 1.4, 0.0), yaw_deg=28.0, n_frames=96, mode="idle"):
    """Smooth-shaded articulated 3D Sung Jinwoo hero with spiked anime hair, hoodie cloak, cyan eyes & blade."""
    cloak_mat = make_material("JinwooHoodie", (0.05, 0.06, 0.095, 1.0), roughness=0.45, metallic=0.15,
                              emission_color=(0.04, 0.14, 0.25, 1.0), emission_strength=0.35)
    shirt_mat = make_material("JinwooShirt", (0.14, 0.17, 0.24, 1.0), roughness=0.55)
    skin_mat = make_material("JinwooSkin", (0.58, 0.42, 0.35, 1.0), roughness=0.45)
    eye_mat = make_material("JinwooCyanEye", (0.18, 0.95, 1.0, 1.0),
                            emission_color=(0.18, 0.95, 1.0, 1.0), emission_strength=8.5)
    blade_mat = make_material("SteelSword", (0.72, 0.85, 1.0, 1.0), roughness=0.10, metallic=0.95,
                              emission_color=(0.25, 0.78, 1.0, 1.0), emission_strength=2.2)

    root = bpy.data.objects.new("JinwooRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = location
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))

    # Tapered athletic chest + broad hoodie shoulders
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.19, radius2=0.30, depth=0.72, location=(0, 0, 1.15))
    torso = bpy.context.active_object
    torso.scale = (1.15, 0.70, 1.0)
    smooth_obj(torso)
    torso.data.materials.append(cloak_mat)
    torso.parent = root

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.24, location=(0, 0.02, 1.44))
    hood = bpy.context.active_object
    hood.scale = (1.42, 0.95, 0.65)
    smooth_obj(hood)
    hood.data.materials.append(cloak_mat)
    hood.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.16, location=(0, 0.0, 1.72))
    head = bpy.context.active_object
    head.scale = (0.95, 1.05, 1.12)
    smooth_obj(head)
    head.data.materials.append(skin_mat)
    head.parent = root

    # Spiky black hair crown + swept locks
    hair_mat = make_material("JinwooHair", (0.02, 0.025, 0.04, 1.0), roughness=0.45)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.175, location=(0, 0.03, 1.77))
    hair = bpy.context.active_object
    hair.scale = (1.02, 1.06, 1.05)
    smooth_obj(hair)
    hair.data.materials.append(hair_mat)
    hair.parent = root
    for hx, hy, hz, rx, rz in [
        (0.0, -0.14, 1.84, 52, 0),
        (-0.11, -0.11, 1.82, 48, 25),
        (0.11, -0.11, 1.82, 48, -25),
        (0.0, 0.14, 1.85, -45, 0),
    ]:
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.065, radius2=0.005, depth=0.22, location=(hx, hy, hz))
        spk = bpy.context.active_object
        spk.rotation_euler = (math.radians(rx), 0.0, math.radians(rz))
        smooth_obj(spk)
        spk.data.materials.append(hair_mat)
        spk.parent = root

    # Piercing glowing cyan hunter eyes
    for ex in (-0.065, 0.065):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(ex, -0.155, 1.71))
        eye = bpy.context.active_object
        eye.scale = (0.052, 0.025, 0.020)
        eye.data.materials.append(eye_mat)
        eye.parent = root

    # Tapered legs in battle stance
    for lx, rx in ((-0.15, -8), (0.16, 10)):
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.075, radius2=0.115, depth=0.86, location=(lx, 0.0, 0.43))
        leg = bpy.context.active_object
        leg.rotation_euler = (math.radians(rx), 0.0, 0.0)
        smooth_obj(leg)
        leg.data.materials.append(shirt_mat)
        leg.parent = root

    # Sword Arm Pivot
    arm_pivot = bpy.data.objects.new("JinwooSwordArm", None)
    bpy.context.collection.objects.link(arm_pivot)
    arm_pivot.parent = root
    arm_pivot.location = (0.34, 0.0, 1.40)

    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.07, depth=0.58, location=(0.04, -0.22, -0.10))
    arm = bpy.context.active_object
    arm.rotation_euler = (math.radians(65), 0.0, 0.0)
    smooth_obj(arm)
    arm.data.materials.append(cloak_mat)
    arm.parent = arm_pivot

    # Sword hilt + gleaming steel/broken blade
    blade_len = 0.36 if mode == "broken_sword" else 1.05
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.06, -0.45 - blade_len * 0.45, 0.02))
    blade = bpy.context.active_object
    blade.scale = (0.032, blade_len, 0.095)
    blade.data.materials.append(blade_mat)
    blade.parent = arm_pivot

    # Subtle sleek blade-sweep arc positioned cleanly to the side (never blocking face/eyes)
    if mode in ("slash", "wolf_battle"):
        arc_mat = make_material("SlashArc", (0.20, 0.88, 1.0, 1.0),
                                emission_color=(0.20, 0.88, 1.0, 1.0), emission_strength=6.5)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.82, minor_radius=0.022, location=(0.45, -0.35, 1.15))
        arc = bpy.context.active_object
        arc.scale = (1.1, 0.85, 0.5)
        arc.rotation_euler = (math.radians(58), math.radians(-28), math.radians(15))
        smooth_obj(arc)
        arc.data.materials.append(arc_mat)
        arc.parent = root

    if mode in ("slash", "wolf_battle"):
        arm_pivot.rotation_euler = (math.radians(-42), math.radians(-15), math.radians(25))
        arm_pivot.keyframe_insert(data_path="rotation_euler", frame=1)
        arm_pivot.rotation_euler = (math.radians(52), math.radians(20), math.radians(-35))
        arm_pivot.keyframe_insert(data_path="rotation_euler", frame=max(8, n_frames // 2))
        arm_pivot.rotation_euler = (math.radians(-18), 0.0, math.radians(15))
        arm_pivot.keyframe_insert(data_path="rotation_euler", frame=n_frames)

        root.keyframe_insert(data_path="location", frame=1)
        root.location = (location[0] + 0.45, location[1] + 0.70, location[2] + 0.12)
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


def build_wolf_pack(n_frames=96):
    """Build 2 smooth-shaded 4-legged Crimson Steel-Fanged Lycan/Raikan hounds leaping."""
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

        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.38, location=(0, 0, 0.68))
        body = bpy.context.active_object
        body.scale = (0.72, 1.65, 0.78)
        smooth_obj(body)
        body.data.materials.append(fur_mat)
        body.parent = wroot

        # Mane dorsal spikes
        for mz in range(3):
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.14, radius2=0.01, depth=0.36,
                                            location=(0, -0.35 + mz * 0.35, 1.04))
            sp = bpy.context.active_object
            sp.rotation_euler = (math.radians(-32), 0.0, 0.0)
            smooth_obj(sp)
            sp.data.materials.append(fur_mat)
            sp.parent = wroot

        # Wolf skull, pointy ears, glowing predator eyes & steel fangs
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.25, radius2=0.07, depth=0.62, location=(0, -0.78, 0.80))
        snout = bpy.context.active_object
        snout.rotation_euler = (math.radians(82), 0.0, 0.0)
        smooth_obj(snout)
        snout.data.materials.append(fur_mat)
        snout.parent = wroot

        # 4 muscular legs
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

            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.08, radius2=0.008, depth=0.25,
                                            location=(side * 0.15, -0.45, 1.08))
            ear = bpy.context.active_object
            smooth_obj(ear)
            ear.data.materials.append(fur_mat)
            ear.parent = wroot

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
    """Build smooth-shaded towering 3D Blue Venom-Fanged Kasaka Swamp Boss serpent framed cleanly below z=3.2m."""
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

    # S-curved smooth armored spine coils rising to z=2.85m so head & fangs stay 100% framed!
    segs = 26
    for i in range(segs):
        t = i / (segs - 1)
        sx = math.sin(t * math.pi * 2.1) * (0.95 - 0.52 * t)
        sy = math.cos(t * math.pi * 1.4) * 0.65
        sz = 0.22 + t * 2.55
        rad = 0.46 * (1.0 - 0.30 * t) + (0.24 if 0.65 < t < 0.92 else 0.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=rad, location=(sx, sy, sz))
        seg = bpy.context.active_object
        seg.scale = (1.16 if t > 0.70 else 1.0, 0.85, 1.12)
        smooth_obj(seg)
        seg.data.materials.append(scale_mat if i % 2 == 0 else belly_mat)
        seg.parent = kroot

    # Menacing cobra hood / horned crest & gaping fangs aimed at foreground hero
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.62, radius2=0.26, depth=1.18, location=(0.04, -0.58, 2.86))
    head = bpy.context.active_object
    head.rotation_euler = (math.radians(105), 0.0, 0.0)
    head.scale = (1.18, 0.82, 1.0)
    smooth_obj(head)
    head.data.materials.append(scale_mat)
    head.parent = kroot

    # Lower jaw for fierce roaring silhouette
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.38, radius2=0.14, depth=0.88, location=(0.04, -0.62, 2.48))
    jaw = bpy.context.active_object
    jaw.rotation_euler = (math.radians(72), 0.0, 0.0)
    smooth_obj(jaw)
    jaw.data.materials.append(belly_mat)
    jaw.parent = kroot

    for side in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.075, radius2=0.008, depth=0.52,
                                        location=(side * 0.21, -0.98, 2.56))
        fang = bpy.context.active_object
        fang.rotation_euler = (math.radians(190), side * math.radians(8), 0.0)
        smooth_obj(fang)
        fang.data.materials.append(fang_mat)
        fang.parent = kroot

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side * 0.28, -0.62, 3.04))
        eye = bpy.context.active_object
        eye.scale = (0.12, 0.08, 0.055)
        eye.rotation_euler = (0.0, side * math.radians(-20), 0.0)
        eye.data.materials.append(eye_mat)
        eye.parent = kroot

    kroot.keyframe_insert(data_path="location", frame=1)
    kroot.keyframe_insert(data_path="rotation_euler", frame=1)
    kroot.location = (location[0] + 0.14, location[1] - 0.30, location[2] + 0.10)
    kroot.rotation_euler = (math.radians(4), math.radians(-4), math.radians(6))
    kroot.keyframe_insert(data_path="location", frame=max(6, n_frames // 2))
    kroot.keyframe_insert(data_path="rotation_euler", frame=max(6, n_frames // 2))
    kroot.location = (location[0], location[1] - 0.45, location[2])
    kroot.rotation_euler = (math.radians(5), math.radians(3), math.radians(-4))
    kroot.keyframe_insert(data_path="location", frame=n_frames)
    kroot.keyframe_insert(data_path="rotation_euler", frame=n_frames)

    return kroot


def add_3d_hud_text(text_str, pal, location=(-1.65, 2.2, 3.45), scale=0.23):
    """Create crisp native 3D extruded luminous HUD text framed safely inside viewport margins."""
    if not text_str:
        return None
    bpy.ops.object.text_add(location=location, rotation=(math.radians(90), 0.0, 0.0))
    txt = bpy.context.active_object
    txt.data.body = str(text_str)
    txt.data.align_x = "CENTER"
    txt.data.extrude = 0.035
    txt.data.bevel_depth = 0.010
    txt.scale = (scale, scale, scale)
    tmat = make_material("HudNeonText", pal["accent"], emission_color=pal["accent"], emission_strength=5.8)
    txt.data.materials.append(tmat)
    return txt


def build_projected_panel_monolith(panel_path, layout, pal, n_frames):
    """Build a 3D holographic frame displaying the clean-cropped manga panel in 3D space."""
    if not panel_path or not os.path.exists(panel_path):
        return None

    img = bpy.data.images.load(str(panel_path), check_existing=True)
    pw, ph = img.size[0], img.size[1]
    if pw <= 0 or ph <= 0:
        pw, ph = 720, 960
    aspect = pw / float(ph)

    if layout == "panel_scroll" or aspect < 0.62:
        disp_w = 3.35 if layout == "split_action" else 4.35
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
        disp_h = 3.75
        disp_w = min(6.2, disp_h * aspect)
        if disp_w < disp_h * aspect:
            disp_h = disp_w / aspect
        center_x = 0.0
        center_y = 2.15
        z_start = 2.10
        z_end = 2.10
    else:  # split_action
        disp_h = 3.65
        disp_w = min(4.15, disp_h * aspect)
        if disp_w < disp_h * aspect:
            disp_h = disp_w / aspect
        center_x = 1.65
        center_y = 2.25
        z_start = 2.10
        z_end = 2.10

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(center_x, center_y, z_start))
    plane = bpy.context.active_object
    plane.rotation_euler = (math.radians(90), 0.0, 0.0)
    plane.scale = (disp_w, disp_h, 1.0)
    if layout == "split_action":
        plane.rotation_euler = (math.radians(90), 0.0, math.radians(-9))

    pmat = bpy.data.materials.new("PanelHoloMat")
    pmat.use_nodes = True
    nodes = pmat.node_tree.nodes
    links = pmat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    if bsdf:
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        em_sock = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if em_sock:
            links.new(tex.outputs["Color"], em_sock)
        set_bsdf_input(bsdf, ["Emission Strength"], 1.15)
        set_bsdf_input(bsdf, ["Roughness"], 0.14)
    plane.data.materials.append(pmat)

    if abs(z_start - z_end) < 0.05:
        frame_mat = make_material("PanelTrim", pal["accent"], emission_color=pal["accent"], emission_strength=3.2)
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(center_x, center_y + 0.04, z_start))
        backer = bpy.context.active_object
        backer.rotation_euler = plane.rotation_euler
        backer.scale = (disp_w + 0.12, disp_h + 0.12, 1.0)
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
        cam.location = (-0.45, -5.15, 1.45)
        target.location = (-0.25, 2.8, 1.95)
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
    else:  # hero_sweep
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

    if preset == "wolf_battle":
        build_jinwoo_rig(location=(-2.55, 1.05, 0.0), yaw_deg=32.0, n_frames=n_frames, mode="wolf_battle")
        build_wolf_pack(n_frames=n_frames)
    elif preset == "jinwoo_slash":
        build_jinwoo_rig(location=(-2.40, 1.35, 0.12), yaw_deg=36.0, n_frames=n_frames, mode="slash")
        build_wolf_pack(n_frames=n_frames)
    elif preset == "system_hud":
        build_jinwoo_rig(location=(-2.05, 1.55, 0.0), yaw_deg=18.0, n_frames=n_frames, mode="idle")
    elif preset == "stairs_walk":
        build_jinwoo_rig(location=(-1.75, -0.35, 0.45), yaw_deg=10.0, n_frames=n_frames, mode="stairs")
    elif preset == "kasaka_boss":
        build_jinwoo_rig(location=(-2.35, 0.65, 0.0), yaw_deg=26.0, n_frames=n_frames, mode="broken_sword")
        build_kasaka_serpent(location=(-1.25, 3.95, 0.0), n_frames=n_frames)
    else:
        build_jinwoo_rig(location=(-2.30, 1.35, 0.0), yaw_deg=30.0, n_frames=n_frames, mode="idle")

    build_projected_panel_monolith(shot.get("panel_path"), layout, pal, n_frames)

    if shot.get("hud_title"):
        hud_x = -1.65 if layout == "split_action" else 0.0
        hud_z = 3.70 if layout != "split_action" else 3.48
        add_3d_hud_text(shot["hud_title"], pal, location=(hud_x, 2.2, hud_z), scale=0.18)

    setup_animated_camera(scene, shot.get("camera_motion", "dolly_in"), layout, n_frames, shot.get("extra") or {})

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
    qual = int(data.get("jpeg_quality", 96))
    for shot in data.get("shots", []):
        render_single_shot(shot, frames_root, fmt, qual)


if __name__ == "__main__":
    main()
'''
