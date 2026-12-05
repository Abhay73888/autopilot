r"""
backend/tests/test_opencode_arena.py — Unit, Security, and Integration Tests for OpenCode Arena
"""

import json
import os
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services.opencode_service import OpenCodeArenaService, _sanitize_text


class TestOpenCodeArena(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_01_production_never_falls_back_to_localhost(self):
        svc = OpenCodeArenaService()
        with patch.dict(os.environ, {"RENDER": "true", "OPENCODE_BASE_URL": ""}, clear=False):
            with patch("backend.app.services.opencode_service.settings") as mock_settings:
                mock_settings.env = "production"
                mock_settings.opencode_base_url = None
                url, mode, display = svc.resolve_base_url()
                self.assertIsNone(url)
                self.assertEqual(mode, "unconfigured")
                self.assertIsNone(display)

        # In production without token, endpoints reject with 401
        with patch.dict(os.environ, {"APP_ENV": "production", "RENDER": "true"}, clear=False):
            res = self.client.get("/api/v1/opencode/status")
            self.assertEqual(res.status_code, 401)

    def test_02_production_accepts_remote_url_and_never_exposes_credentials(self):
        svc = OpenCodeArenaService()
        with patch.dict(
            os.environ,
            {
                "RENDER": "true",
                "OPENCODE_BASE_URL": "https://opencode-tunnel.example.com/",
                "OPENCODE_SERVER_PASSWORD": "super-secret-password-999",
                "OPENCODE_BEARER_TOKEN": "tok-secret-value-123",
            },
            clear=False,
        ):
            with patch("backend.app.services.opencode_service.settings") as mock_settings:
                mock_settings.env = "production"
                mock_settings.opencode_base_url = "https://opencode-tunnel.example.com/"
                mock_settings.opencode_password = "super-secret-password-999"
                mock_settings.opencode_bearer_token = "tok-secret-value-123"
                mock_settings.opencode_username = "opencode"
                mock_settings.opencode_timeout_sec = 60.0

                url, mode, display = svc.resolve_base_url()
                self.assertEqual(url, "https://opencode-tunnel.example.com")
                self.assertEqual(mode, "remote")
                self.assertEqual(display, "https://opencode-tunnel.example.com")

                # Sanitization scrubs secrets cleanly
                sanitized = _sanitize_text("Authorization: Bearer sk-abcdef1234567890 failed with Basic dXNlcjpwYXNz")
                self.assertNotIn("sk-abcdef1234567890", sanitized)
                self.assertNotIn("dXNlcjpwYXNz", sanitized)
                self.assertIn("<REDACTED_CREDENTIAL>", sanitized)

    def test_03_session_id_validation_blocks_path_traversal(self):
        res = self.client.get("/api/v1/opencode/sessions/..%2F..%2Fetc%2Fpasswd")
        self.assertIn(res.status_code, (400, 404))

        res2 = self.client.post(
            "/api/v1/opencode/sessions/bad_session_id/prompt",
            json={"prompt": "test"},
        )
        self.assertEqual(res2.status_code, 400)
        self.assertFalse(res2.json()["success"])

    def test_04_mocked_endpoints_lifecycle_stream_and_error_logs(self):
        svc = OpenCodeArenaService()
        svc.clear_logs()

        # Mock httpx.AsyncClient behavior cleanly
        mock_responses = {
            ("GET", "/global/health"): httpx.Response(200, json={"healthy": True, "version": "1.19.6"}),
            ("GET", "/config"): httpx.Response(200, json={"model": "arena/coding-router-preview"}),
            ("GET", "/provider"): httpx.Response(
                200,
                json={
                    "connected": ["arena", "opencode"],
                    "all": [
                        {
                            "id": "arena",
                            "name": "Arena AI",
                            "models": {"coding-router-preview": {"name": "Arena Coding Router"}},
                        },
                        {
                            "id": "opencode",
                            "name": "OpenCode",
                            "models": {"big-pickle": {"name": "Big Pickle"}},
                        },
                    ],
                },
            ),
            ("GET", "/agent"): httpx.Response(200, json=[{"name": "build", "mode": "primary", "description": "Coder"}]),
            ("GET", "/session/status"): httpx.Response(200, json={"ses_test123": {"type": "idle"}}),
            ("GET", "/session"): httpx.Response(
                200,
                json=[
                    {
                        "id": "ses_test123",
                        "title": "Test Arena Session",
                        "directory": "C:\\work",
                        "agent": "build",
                        "model": {"providerID": "arena", "modelID": "coding-router-preview"},
                        "version": "1.19.6",
                        "time": {"created": 1000, "updated": 2000},
                    }
                ],
            ),
            ("POST", "/session"): httpx.Response(
                200,
                json={"id": "ses_created999", "title": "Created Session"},
            ),
            ("GET", "/session/ses_test123"): httpx.Response(
                200,
                json={"id": "ses_test123", "title": "Test Arena Session", "directory": "C:\\work"},
            ),
            ("GET", "/session/ses_test123/message"): httpx.Response(
                200,
                json=[
                    {
                        "info": {"id": "msg_1", "role": "user"},
                        "parts": [{"type": "text", "text": "hello"}],
                    },
                    {
                        "info": {
                            "id": "msg_2",
                            "role": "assistant",
                            "providerID": "arena",
                            "modelID": "coding-router-preview",
                            "error": {
                                "name": "APIError",
                                "data": {"statusCode": 401, "message": "missing or invalid bearer token"},
                            },
                        },
                        "parts": [],
                    },
                ],
            ),
            ("POST", "/session/ses_test123/message"): httpx.Response(
                200,
                json={
                    "info": {
                        "id": "msg_3",
                        "role": "assistant",
                        "providerID": "arena",
                        "modelID": "coding-router-preview",
                        "tokens": {"total": 42},
                    },
                    "parts": [{"type": "text", "text": "SYNTHETIC_OK"}],
                },
            ),
            ("POST", "/session/ses_test123/abort"): httpx.Response(200, json=True),
        }

        class FakeStream:
            status_code = 200

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def aiter_lines(self):
                events = [
                    {"type": "server.connected", "properties": {}},
                    {
                        "type": "message.updated",
                        "properties": {"info": {"id": "msg_s1", "role": "assistant", "sessionID": "ses_test123"}},
                    },
                    {
                        "type": "message.part.delta",
                        "properties": {
                            "sessionID": "ses_test123",
                            "messageID": "msg_s1",
                            "partID": "prt_1",
                            "field": "text",
                            "delta": "STREAM_HELLO",
                        },
                    },
                    {"type": "session.idle", "properties": {"sessionID": "ses_test123"}},
                ]
                for ev in events:
                    yield f"data: {json.dumps(ev)}"

        class FakeAsyncClient:
            def __init__(self, **kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def get(self, url, **kwargs):
                return mock_responses.get(("GET", url), httpx.Response(404, json={"error": "not mocked"}))

            async def post(self, url, **kwargs):
                if url == "/session/ses_test123/prompt_async":
                    return httpx.Response(204)
                return mock_responses.get(("POST", url), httpx.Response(404, json={"error": "not mocked"}))

            def stream(self, method, url, **kwargs):
                return FakeStream()

        with patch("backend.app.services.opencode_service.opencode_service", svc), \
             patch("backend.app.api.v1.opencode.opencode_service", svc), \
             patch("backend.app.services.opencode_service.httpx.AsyncClient", FakeAsyncClient):

            r_st = self.client.get("/api/v1/opencode/status")
            self.assertEqual(r_st.status_code, 200)
            self.assertTrue(r_st.json()["data"]["connected"])
            self.assertEqual(r_st.json()["data"]["version"], "1.19.6")
            self.assertTrue(r_st.json()["data"]["arenaConnected"])

            r_mod = self.client.get("/api/v1/opencode/models")
            self.assertEqual(r_mod.status_code, 200)
            model_ids = [m["id"] for m in r_mod.json()["data"]["models"]]
            self.assertIn("arena/coding-router-preview", model_ids)
            self.assertIn("opencode/big-pickle", model_ids)

            r_ses = self.client.get("/api/v1/opencode/sessions")
            self.assertEqual(r_ses.status_code, 200)
            self.assertEqual(r_ses.json()["data"]["sessions"][0]["id"], "ses_test123")

            r_new = self.client.post("/api/v1/opencode/sessions", json={"title": "Created Session"})
            self.assertEqual(r_new.status_code, 200)
            self.assertEqual(r_new.json()["data"]["id"], "ses_created999")

            r_det = self.client.get("/api/v1/opencode/sessions/ses_test123")
            self.assertEqual(r_det.status_code, 200)
            self.assertEqual(len(r_det.json()["data"]["messages"]), 2)

            r_prompt = self.client.post(
                "/api/v1/opencode/sessions/ses_test123/prompt",
                json={"prompt": "Say hi", "providerID": "arena", "modelID": "coding-router-preview"},
            )
            self.assertEqual(r_prompt.status_code, 200)
            self.assertEqual(r_prompt.json()["data"]["text"], "SYNTHETIC_OK")

            r_stream = self.client.post(
                "/api/v1/opencode/sessions/ses_test123/stream",
                json={"prompt": "Stream hi", "providerID": "arena", "modelID": "coding-router-preview"},
            )
            self.assertEqual(r_stream.status_code, 200)
            self.assertIn("text/event-stream", r_stream.headers.get("content-type", ""))
            self.assertIn("STREAM_HELLO", r_stream.text)

            r_abort = self.client.post("/api/v1/opencode/sessions/ses_test123/abort")
            self.assertEqual(r_abort.status_code, 200)
            self.assertTrue(r_abort.json()["data"]["aborted"])

            r_logs = self.client.get("/api/v1/opencode/logs")
            self.assertEqual(r_logs.status_code, 200)
            self.assertGreaterEqual(len(r_logs.json()["data"]["logs"]), 1)

            r_clr = self.client.delete("/api/v1/opencode/logs")
            self.assertEqual(r_clr.status_code, 200)

    def test_05_dashboard_ui_and_static_js_served(self):
        r_html = self.client.get("/")
        self.assertEqual(r_html.status_code, 200)
        html = r_html.text
        self.assertIn("view-opencode-arena", html)
        self.assertIn("switchNav('opencode-arena')", html)
        self.assertIn("/static/js/opencode_arena.js", html)
        self.assertIn("opencodeModelSelect", html)
        self.assertIn("opencodeSessionsList", html)
        self.assertIn("opencodeChatFeed", html)
        self.assertIn("btnOpencodeStop", html)
        self.assertIn("opencodeErrorLogsList", html)

        r_js = self.client.get("/static/js/opencode_arena.js")
        self.assertEqual(r_js.status_code, 200)
        self.assertIn("initOpenCodeArena", r_js.text)
        self.assertIn("/api/v1/opencode/sessions/", r_js.text)


if __name__ == "__main__":
    unittest.main()
