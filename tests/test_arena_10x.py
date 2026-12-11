"""Regression tests for Arena LLM integration, cinematic video FX, Shorts validation, and metadata."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agents.publisher import YouTubePublisher
from core.db import DB
from core.llm import ArenaLLM, LLM, _normalize_provider
from pipeline.effects import build_cinematic_video_filter
from pipeline.validate import validate


class TestArena10xUpgrades(unittest.TestCase):
    def test_normalize_provider_arena_aliases(self):
        for alias in ("arena", "opencode", "opencode-arena", "opencode_arena"):
            self.assertEqual(_normalize_provider(alias), "arena")

    def test_arena_llm_prefers_direct_with_min_max_tokens(self):
        captured = {}

        class _Resp:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return json.dumps({"choices": [{"message": {"content": '{"ok": true}'}}]}).encode("utf-8")

        def _fake_urlopen(req, timeout=0):
            captured["body"] = json.loads(req.data.decode("utf-8"))
            captured["auth"] = req.get_header("Authorization")
            return _Resp()

        llm = ArenaLLM(api_key="test-arena-key", opencode_url="http://127.0.0.1:4096")
        with patch("urllib.request.urlopen", side_effect=_fake_urlopen):
            out = llm.generate("test prompt", max_tokens=512, use_opencode_session=False)

        self.assertEqual(out, '{"ok": true}')
        self.assertGreaterEqual(captured["body"]["max_tokens"], 16384)
        self.assertEqual(captured["auth"], "Bearer test-arena-key")

    def test_llm_wrapper_selects_arena_provider(self):
        with patch.dict(os.environ, {"LLM_PROVIDER": "arena", "ARENA_API_KEY": "k_test"}, clear=False):
            llm = LLM(force_mock=False)
            self.assertEqual(llm.backend.name, "arena")

    def test_cinematic_video_filter_includes_grade_and_grain(self):
        filt, applied = build_cinematic_video_filter(
            1080, 1920, 30, emotion="panicked", role="reveal", is_first=True,
            effects_cfg={"color_grade": True, "film_grain": True, "vignette_pulse": False, "camera_shake": True, "flash_cut": True},
        )
        self.assertIn("colorbalance=", filt)
        self.assertIn("noise=alls=7", filt)
        self.assertIn("scale=1080:1920", filt)
        self.assertTrue(applied.get("camera_shake"))
        self.assertEqual(applied.get("color_grade"), "teal_orange")

    def test_shorts_publisher_metadata_preserves_tag_and_fair_use(self):
        tmp = Path(tempfile.mkdtemp())
        db = DB(tmp / "test.db")
        try:
            pub = YouTubePublisher(db=db, dry_run=True)
            row = {
                "id": 1,
                "title": "Test Mystery Short",
                "topic": "Mystery",
                "caption": "Short caption",
                "hashtags": json.dumps(["#Shorts", "#Mystery"]),
                "script_json": json.dumps({
                    "profile": "shorts",
                    "tags": ["Hindi Mystery", "Sci Fi Shorts", "Observer Files"],
                    "chapters": [{"n": 1, "title": "Hook", "start_sec": 0.0}],
                    "comment_bait": "Aap kya karte? Comment karein!",
                }),
            }
            meta = pub._build_metadata(row, "public", None)
            self.assertIn("#shorts", meta["snippet"]["title"].lower())
            self.assertIn("FAIR USE", meta["snippet"]["description"])
            self.assertIn("00:00 Hook", meta["snippet"]["description"])
            self.assertIn("Hindi Mystery", meta["snippet"]["tags"])
            self.assertFalse(meta["status"]["selfDeclaredMadeForKids"])
            self.assertEqual(meta["status"]["privacyStatus"], "public")
        finally:
            db.close()

    def test_validate_respects_script_shorts_profile_with_chapters(self):
        tmp = Path(tempfile.mkdtemp())
        fake_mp4 = tmp / "final.mp4"
        fake_mp4.write_bytes(b"\x00" * 100_000)
        fake_probe = {
            "format": {"duration": "41.5", "size": "100000"},
            "streams": [
                {"codec_type": "video", "codec_name": "h264", "width": 1080, "height": 1920, "pix_fmt": "yuv420p", "r_frame_rate": "30/1"},
                {"codec_type": "audio", "codec_name": "aac", "sample_rate": "44100"},
            ],
        }
        manifest = {"script": {"profile": "shorts", "chapters": [{"n": 1, "title": "Intro", "start_sec": 0}]}}
        with patch("pipeline.validate.probe", return_value=fake_probe):
            rep = validate(fake_mp4, manifest=manifest, deep=False)
        self.assertEqual(rep.facts["profile"], "shorts")
        self.assertFalse(any(i.code in ("TOO_SHORT", "RESOLUTION") for i in rep.fatals))


if __name__ == "__main__":
    unittest.main()
