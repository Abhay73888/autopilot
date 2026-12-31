"""
tests/test_blender_3d_engine.py — Unit tests for Blender 3D engine & widescreen recap validation.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from agents.publisher import YouTubePublisher
from core.db import DB
from pipeline.blender_3d_engine import (
    BlenderShotSpec,
    build_isolated_blender_env,
    build_manifest_payload,
    crop_panel_margins,
    find_blender_bin,
)
from pipeline.validate import get_validation_limits, validate


class TestBlender3DEngineUnit(unittest.TestCase):
    def test_shot_frame_count_and_env_isolation(self):
        shot = BlenderShotSpec(shot_id="s01", duration_sec=4.5, fps=24)
        self.assertEqual(shot.frame_count(), 108)

        with tempfile.TemporaryDirectory() as td:
            env = build_isolated_blender_env(td)
            self.assertEqual(Path(env["TMP"]).parent, Path(td))
            self.assertEqual(Path(env["TEMP"]), Path(env["TMP"]))
            self.assertEqual(Path(env["BLENDER_USER_CONFIG"]).parent, Path(td))
            self.assertTrue(Path(env["TMP"]).exists())
            self.assertTrue(Path(env["BLENDER_USER_CONFIG"]).exists())

    def test_crop_panel_margins_strips_white_bands(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "raw.jpg"
            out_dir = Path(td) / "clean"
            im = Image.new("RGB", (400, 600), (255, 255, 255))
            # Draw dark blue comic panel in the middle [y=120..480]
            for y in range(120, 480):
                for x in range(20, 380):
                    im.putpixel((x, y), (20, 45, 95))
            im.save(src, "JPEG")

            clean = crop_panel_margins(src, out_dir)
            self.assertTrue(clean.exists())
            with Image.open(clean) as trimmed:
                tw, th = trimmed.size
            self.assertLess(th, 420)
            self.assertGreaterEqual(th, 340)
            self.assertGreaterEqual(tw, 350)

    def test_find_blender_bin_with_explicit_mock(self):
        with tempfile.TemporaryDirectory() as td:
            fake = Path(td) / "blender.exe"
            fake.write_text("stub", encoding="utf-8")
            self.assertEqual(find_blender_bin(fake), fake)

    def test_crop_panel_margins_strips_uniform_gray_bands(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "raw_gray.jpg"
            out_dir = Path(td) / "clean"
            im = Image.new("RGB", (400, 620), (96, 96, 96))
            for y in range(140, 480):
                for x in range(16, 384):
                    im.putpixel((x, y), (30, 80 + ((x + y) % 90), 160))
            im.save(src, "JPEG")

            clean = crop_panel_margins(src, out_dir)
            with Image.open(clean) as trimmed:
                tw, th = trimmed.size
            self.assertLess(th, 390)
            self.assertGreaterEqual(tw, 350)

    def test_fast_render_defaults_disable_raytracing(self):
        shot = BlenderShotSpec(shot_id="fast_check", duration_sec=3.0)
        self.assertFalse(shot.use_raytracing)
        self.assertEqual(shot.samples, 3)

    def test_manifest_payload_uses_cleaned_panels(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "panel.jpg"
            im = Image.new("RGB", (300, 300), (15, 25, 60))
            im.save(src, "JPEG")
            shot = BlenderShotSpec(shot_id="s_test", duration_sec=2.0, panel_path=str(src))
            payload = build_manifest_payload([shot], Path(td) / "frames", clean_panels_dir=Path(td) / "clean")
            self.assertEqual(len(payload["shots"]), 1)
            cleaned_path = Path(payload["shots"][0]["panel_path"])
            self.assertTrue(cleaned_path.exists())
            self.assertIn("clean_", cleaned_path.name)


class TestRecapValidationAndMetadata(unittest.TestCase):
    def test_recap_profile_accepts_3min_widescreen_without_fatal(self):
        limits = get_validation_limits("recap")
        self.assertEqual(limits["profile_name"], "recap")
        self.assertEqual(limits["min_sec"], 60)

        with tempfile.TemporaryDirectory() as td:
            mp4 = Path(td) / "ep15.mp4"
            mp4.write_bytes(b"\x00\x00\x00\x18ftypmp42moov" + b"0" * 80000)

            manifest = {
                "profile": "recap",
                "script": {
                    "profile": "recap",
                    "title": "Solo Leveling Chapter 15 3D Breakdown",
                    "comment_bait": "Aapko Kasaka boss fight aur Level 15 twist kaisa laga?",
                    "chapters": [
                        {"title": "Wolf Hunt", "start_sec": 0.0},
                        {"title": "Wolf Slayer Title", "start_sec": 60.0},
                        {"title": "Kasaka Boss", "start_sec": 135.0},
                    ],
                },
                "words": [{"word": f"w{i}"} for i in range(180)],
                "scenes": [{"provider": "blender_3d_eevee_next"}],
                "narration": {"engines_used": ["gemini-2.5-flash-preview-tts"], "lines": []},
            }
            fake_probe = {
                "format": {"duration": "195.0"},
                "streams": [
                    {"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 1080, "pix_fmt": "yuv420p", "r_frame_rate": "24/1", "duration": "195.0"},
                    {"codec_type": "audio", "codec_name": "aac", "sample_rate": "44100", "duration": "195.0"},
                ],
            }
            with patch("pipeline.validate.probe", return_value=fake_probe):
                rep = validate(mp4, manifest=manifest, deep=False)
            self.assertTrue(rep.ok, f"Unexpected fatals: {rep.fatals}")
            self.assertEqual(rep.facts["profile"], "recap")
            codes = {i.code for i in rep.issues}
            self.assertNotIn("TOO_SHORT", codes)
            self.assertNotIn("NOT_A_SHORT", codes)
            self.assertNotIn("RESOLUTION", codes)

    def test_publisher_recap_metadata_includes_fair_use_and_comments_on(self):
        with tempfile.TemporaryDirectory() as td:
            db = DB(Path(td) / "test.db")
            try:
                pub = YouTubePublisher(db=db, dry_run=True)
                row = {
                    "id": 1,
                    "title": "Solo Leveling Ch 15 in 3D #shorts",
                    "topic": "Solo Leveling Ch 15",
                    "caption": "Hindi 3D breakdown of Chapter 15.",
                    "hashtags": json.dumps(["SoloLeveling", "AnimeHindi", "Shorts"]),
                    "script_json": json.dumps({
                        "profile": "recap",
                        "caption": "Sung Jinwoo fights Raikan and faces Kasaka!",
                        "attribution": "Credits: Chugong, DUBU (REDICE Studio), D&C Media.",
                        "comment_bait": "Kya Jinwoo Kasaka ko bina talwar hara payega?",
                        "chapters": [
                            {"title": "Intro", "start_sec": 0.0},
                            {"title": "Kasaka", "start_sec": 120.0},
                        ],
                    }),
                }
                meta = pub._build_metadata(row, "public", None)
                self.assertNotIn("#shorts", meta["snippet"]["title"].lower())
                desc = meta["snippet"]["description"]
                self.assertIn("Section 107", desc)
                self.assertIn("REDICE Studio", desc)
                self.assertIn("00:00", desc)
                self.assertIs(meta["status"]["selfDeclaredMadeForKids"], False)
            finally:
                try:
                    db.close()
                except Exception:
                    pass


class TestSoloLevelingCh15ScenePlan(unittest.TestCase):
    def test_ch15_scene_plan_integrity(self):
        from scripts.produce_solo_leveling_ch15_3d import SCENES

        self.assertGreaterEqual(len(SCENES), 15)
        ids = [s["shot_id"] for s in SCENES]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate shot_id in SCENES")
        speakers = {s["speaker"] for s in SCENES}
        self.assertTrue({"narrator", "jinwoo", "system"}.issubset(speakers))
        envs = {s["environment"] for s in SCENES}
        self.assertTrue({"dungeon_wolves", "system_hologram", "subway_stairs", "swamp_boss"}.issubset(envs))
        for s in SCENES:
            self.assertTrue(s["text_speak"].strip())
            self.assertTrue(s["text_sub"].strip())
            self.assertTrue(s["en_sub"].strip())
            self.assertTrue(all(ord(ch) < 0x1F000 for ch in s["text_sub"]), f"Emoji in ASS text_sub: {s['text_sub']}")


class TestRagnarokCh16ScenePlan(unittest.TestCase):
    def test_ragnarok_ch16_scene_plan_integrity(self):
        from scripts.produce_solo_leveling_ragnarok_ch16_3d import SCENES

        self.assertGreaterEqual(len(SCENES), 15)
        ids = [s["shot_id"] for s in SCENES]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate shot_id in Ch16 SCENES")
        speakers = {s["speaker"] for s in SCENES}
        self.assertTrue({"narrator", "suho", "demon", "system"}.issubset(speakers))
        envs = {s["environment"] for s in SCENES}
        self.assertTrue({"subway_rails", "demon_factory", "gold_quest"}.issubset(envs))
        for s in SCENES:
            self.assertTrue(s["text_speak"].strip())
            self.assertTrue(s["text_sub"].strip())
            self.assertTrue(s["en_sub"].strip())
            self.assertTrue(all(ord(ch) < 0x1F000 for ch in s["text_sub"]), f"Emoji in ASS text_sub: {s['text_sub']}")


    def test_ch17_blender_presets_in_manifest(self):
        shot1 = BlenderShotSpec(
            shot_id="ch17_brocky",
            duration_sec=3.0,
            environment="demon_factory",
            mood="beast_silver",
            camera_motion="tactical_overhead",
            action_preset="brocky_arise",
            extra={"suit": "beast"},
        )
        shot2 = BlenderShotSpec(
            shot_id="ch17_rift",
            duration_sec=3.0,
            environment="crimson_gate",
            mood="crimson_danger",
            camera_motion="hero_sweep",
            action_preset="crimson_rift",
            extra={"suit": "beast"},
        )
        with tempfile.TemporaryDirectory() as td:
            payload = build_manifest_payload([shot1, shot2], Path(td) / "frames")
            self.assertEqual(len(payload["shots"]), 2)
            self.assertEqual(payload["shots"][0]["camera_motion"], "tactical_overhead")
            self.assertEqual(payload["shots"][0]["action_preset"], "brocky_arise")
            self.assertEqual(payload["shots"][1]["environment"], "crimson_gate")
            self.assertEqual(payload["shots"][1]["action_preset"], "crimson_rift")


class TestRagnarokCh17ScenePlan(unittest.TestCase):
    def test_ragnarok_ch17_scene_plan_integrity(self):
        from scripts.produce_solo_leveling_ragnarok_ch17_3d import SCENES, build_chapters_from_timing

        self.assertGreaterEqual(len(SCENES), 16)
        ids = [s["shot_id"] for s in SCENES]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate shot_id in Ch17 SCENES")
        speakers = {s["speaker"] for s in SCENES}
        self.assertTrue({"narrator", "suho", "beru", "demon", "system"}.issubset(speakers))
        envs = {s["environment"] for s in SCENES}
        self.assertTrue({"demon_factory", "crimson_gate", "gold_quest", "system_hologram"}.issubset(envs))
        motions = {s["camera_motion"] for s in SCENES}
        self.assertIn("tactical_overhead", motions)
        presets = {s["action_preset"] for s in SCENES}
        self.assertTrue({"brocky_arise", "crimson_rift"}.issubset(presets))
        for s in SCENES:
            self.assertTrue(s["text_speak"].strip())
            self.assertTrue(s["text_sub"].strip())
            self.assertTrue(s["en_sub"].strip())
            self.assertNotIn("—", s["text_speak"])
            self.assertNotIn("...", s["text_speak"])
            self.assertTrue(all(ord(ch) < 0x1F000 for ch in s["text_sub"]), f"Emoji in ASS text_sub: {s['text_sub']}")

        chapters = build_chapters_from_timing([{"duration": 6.0} for _ in SCENES])
        self.assertEqual(len(chapters), len(SCENES))
        self.assertEqual(chapters[0]["start_sec"], 0.0)


if __name__ == "__main__":
    unittest.main()
