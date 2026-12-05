r"""
backend/app/services/opencode_service.py — Dedicated OpenCode Arena Integration Service

Connects AUTOPILOT AI securely to an existing OpenCode server instance (`opencode serve`)
via official OpenCode HTTP + SSE endpoints:
- Health & configuration monitoring: GET /global/health, /config, /provider, /agent, /session/status
- Session lifecycle: GET/POST /session, GET /session/{id}, GET /session/{id}/message
- Prompt & real-time streaming: POST /session/{id}/message, POST /session/{id}/prompt_async + GET /event
- Execution control: POST /session/{id}/abort
"""

from __future__ import annotations

import asyncio
import json
import os
import re
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, AsyncGenerator, Deque, Dict, List, Optional, Tuple
from urllib.parse import urlparse

import httpx

from ..core.config import settings
from ..core.exceptions import AppException
from ..core.logging import api_logger

_SESSION_ID_RE = re.compile(r"^ses[A-Za-z0-9_-]{3,96}$")
_SECRET_REDACT_RE = re.compile(
    r"(Bearer\s+(?!token\b)[A-Za-z0-9._~+/=-]{12,}|Basic\s+[A-Za-z0-9+/=]{8,}|sk-[A-Za-z0-9_-]{10,})",
    re.IGNORECASE,
)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sanitize_text(text: Any) -> str:
    if text is None:
        return ""
    s = str(text)
    return _SECRET_REDACT_RE.sub("<REDACTED_CREDENTIAL>", s)


def _sanitize_error_obj(err: Any) -> Optional[Dict[str, Any]]:
    if not err or not isinstance(err, dict):
        return None
    data = err.get("data") if isinstance(err.get("data"), dict) else {}
    msg = data.get("message") or err.get("message") or str(err)
    return {
        "name": err.get("name", "Error"),
        "statusCode": data.get("statusCode"),
        "message": _sanitize_text(msg),
        "url": (data.get("metadata") or {}).get("url") if isinstance(data.get("metadata"), dict) else None,
        "isRetryable": data.get("isRetryable", False),
    }


def _extract_model_tuple(model_str: Optional[str]) -> Optional[Dict[str, str]]:
    if not model_str or "/" not in model_str:
        return None
    provider_id, model_id = model_str.split("/", 1)
    return {"providerID": provider_id.strip(), "modelID": model_id.strip()}


class OpenCodeArenaService:
    """Thread-safe / async service managing AUTOPILOT <-> OpenCode Arena communication."""

    def __init__(self) -> None:
        self._error_logs: Deque[Dict[str, Any]] = deque(maxlen=150)
        self._task_states: Dict[str, Dict[str, Any]] = {}
        self._repo_root = str(Path(__file__).resolve().parent.parent.parent.parent)

    def is_production(self) -> bool:
        return (
            settings.env in ("production", "prod")
            or os.getenv("APP_ENV", "").strip().lower() in ("production", "prod")
            or os.getenv("RENDER", "").strip().lower() == "true"
        )

    def resolve_base_url(self) -> Tuple[Optional[str], str, Optional[str]]:
        """
        Resolves the OpenCode server URL safely.
        Returns (base_url, mode, masked_display).
        Never defaults to localhost in production.
        """
        raw = (settings.opencode_base_url or os.getenv("OPENCODE_BASE_URL") or "").strip().rstrip("/")
        if raw:
            parsed = urlparse(raw)
            host = (parsed.hostname or "").lower()
            mode = "local" if host in ("127.0.0.1", "localhost", "::1") else "remote"
            display = f"{parsed.scheme or 'http'}://{parsed.netloc}" if parsed.netloc else raw
            return raw, mode, display

        if self.is_production():
            return None, "unconfigured", None

        local_default = (os.getenv("OPENCODE_LOCAL_DEFAULT_URL") or "http://127.0.0.1:4096").strip().rstrip("/")
        parsed = urlparse(local_default)
        return local_default, "local", f"{parsed.scheme}://{parsed.netloc}"

    def _default_directory(self, directory: Optional[str] = None) -> Optional[str]:
        if directory and directory.strip():
            return directory.strip()
        ws_env = (settings.opencode_workspace_dir or os.getenv("OPENCODE_WORKSPACE_DIR") or "").strip()
        if ws_env:
            return ws_env
        if not self.is_production() and Path(self._repo_root).exists():
            return self._repo_root
        return None

    def _client_kwargs(self, base_url: str, timeout: Optional[float] = None) -> Dict[str, Any]:
        parsed = urlparse(base_url)
        host = (parsed.hostname or "").lower()
        is_loopback = host in ("127.0.0.1", "localhost", "::1")

        headers: Dict[str, str] = {"Accept": "application/json"}
        bearer = (settings.opencode_bearer_token or os.getenv("OPENCODE_BEARER_TOKEN") or "").strip()
        password = (settings.opencode_password or os.getenv("OPENCODE_SERVER_PASSWORD") or "").strip()
        username = (settings.opencode_username or os.getenv("OPENCODE_SERVER_USERNAME") or "opencode").strip()

        auth = None
        if bearer:
            headers["Authorization"] = f"Bearer {bearer}"
        elif password:
            auth = (username, password)

        effective_timeout = timeout if timeout is not None else float(settings.opencode_timeout_sec or 120.0)
        return {
            "base_url": base_url,
            "headers": headers,
            "auth": auth,
            # Bypass system HTTP_PROXY for loopback so Windows proxy rules don't reject 127.0.0.1
            "trust_env": not is_loopback,
            "timeout": effective_timeout,
        }

    def _auth_mode(self) -> str:
        if (settings.opencode_bearer_token or os.getenv("OPENCODE_BEARER_TOKEN") or "").strip():
            return "bearer"
        if (settings.opencode_password or os.getenv("OPENCODE_SERVER_PASSWORD") or "").strip():
            return "basic"
        return "none"

    def _validate_session_id(self, session_id: str) -> str:
        sid = (session_id or "").strip()
        if not _SESSION_ID_RE.match(sid):
            raise AppException(
                code="INVALID_SESSION_ID",
                message=f"Invalid OpenCode session ID format: '{sid[:32]}'",
                status_code=400,
            )
        return sid

    def _record_log(
        self,
        level: str,
        source: str,
        message: str,
        session_id: Optional[str] = None,
        status_code: Optional[int] = None,
    ) -> None:
        entry = {
            "id": f"log_{int(datetime.now(timezone.utc).timestamp() * 1000)}_{len(self._error_logs)}",
            "timestamp": _now_iso(),
            "level": level,
            "source": source,
            "sessionId": session_id,
            "statusCode": status_code,
            "message": _sanitize_text(message)[:1000],
        }
        self._error_logs.appendleft(entry)
        if level in ("error", "critical"):
            api_logger.error(f"[opencode:{source}] {entry['message']}")

    def get_logs(self, limit: int = 50) -> Dict[str, Any]:
        return {
            "logs": list(self._error_logs)[:max(1, min(limit, 150))],
            "tasks": dict(self._task_states),
        }

    def clear_logs(self) -> int:
        cnt = len(self._error_logs)
        self._error_logs.clear()
        return cnt

    async def get_status(self) -> Dict[str, Any]:
        base_url, mode, display = self.resolve_base_url()
        is_prod = self.is_production()
        checked_at = _now_iso()

        if not base_url:
            msg = "OPENCODE_BASE_URL is not configured for production deployment."
            return {
                "configured": False,
                "connected": False,
                "healthy": False,
                "version": None,
                "mode": mode,
                "isProduction": is_prod,
                "serverDisplay": None,
                "defaultModel": None,
                "authMode": self._auth_mode(),
                "arenaConnected": False,
                "opencodeConnected": False,
                "activeSessionsCount": 0,
                "runningTasksCount": sum(1 for t in self._task_states.values() if t.get("status") in ("running", "streaming")),
                "lastCheckedAt": checked_at,
                "lastError": msg,
            }

        try:
            async with httpx.AsyncClient(**self._client_kwargs(base_url, timeout=8.0)) as client:
                r_health = await client.get("/global/health")
                if r_health.status_code != 200:
                    err_msg = f"OpenCode health check failed (HTTP {r_health.status_code})"
                    self._record_log("error", "health", err_msg, status_code=r_health.status_code)
                    return {
                        "configured": True,
                        "connected": False,
                        "healthy": False,
                        "version": None,
                        "mode": mode,
                        "isProduction": is_prod,
                        "serverDisplay": display,
                        "defaultModel": None,
                        "authMode": self._auth_mode(),
                        "arenaConnected": False,
                        "opencodeConnected": False,
                        "activeSessionsCount": 0,
                        "runningTasksCount": sum(1 for t in self._task_states.values() if t.get("status") in ("running", "streaming")),
                        "lastCheckedAt": checked_at,
                        "lastError": err_msg,
                    }

                health_data = r_health.json()
                healthy = bool(health_data.get("healthy", True))
                version = health_data.get("version")

                default_model = None
                arena_connected = False
                opencode_connected = False
                active_sessions = 0
                warning_msg = None

                r_cfg, r_prov, r_stat = await asyncio.gather(
                    client.get("/config"),
                    client.get("/provider"),
                    client.get("/session/status"),
                    return_exceptions=True,
                )

                if isinstance(r_cfg, httpx.Response) and r_cfg.status_code == 200:
                    cfg_json = r_cfg.json()
                    default_model = cfg_json.get("model")
                    arena_opt = (cfg_json.get("provider") or {}).get("arena", {}).get("options", {})
                    if isinstance(arena_opt, dict) and arena_opt.get("apiKey") == "":
                        warning_msg = "Arena provider options.apiKey evaluated to empty string; verify ~/.config/opencode/opencode.json or ARENA_API_KEY."

                if isinstance(r_prov, httpx.Response) and r_prov.status_code == 200:
                    prov_json = r_prov.json()
                    connected_ids = set(prov_json.get("connected") or [])
                    arena_connected = "arena" in connected_ids
                    opencode_connected = "opencode" in connected_ids

                if isinstance(r_stat, httpx.Response) and r_stat.status_code == 200:
                    stat_json = r_stat.json()
                    if isinstance(stat_json, dict):
                        active_sessions = sum(1 for v in stat_json.values() if isinstance(v, dict) and v.get("type") == "busy")

                return {
                    "configured": True,
                    "connected": True,
                    "healthy": healthy,
                    "version": version,
                    "mode": mode,
                    "isProduction": is_prod,
                    "serverDisplay": display,
                    "defaultModel": default_model,
                    "authMode": self._auth_mode(),
                    "arenaConnected": arena_connected,
                    "opencodeConnected": opencode_connected,
                    "activeSessionsCount": active_sessions,
                    "runningTasksCount": sum(1 for t in self._task_states.values() if t.get("status") in ("running", "streaming")),
                    "lastCheckedAt": checked_at,
                    "lastError": warning_msg,
                }
        except Exception as exc:
            err_msg = f"Cannot reach OpenCode server ({display}): {_sanitize_text(exc)}"
            self._record_log("error", "connection", err_msg)
            return {
                "configured": True,
                "connected": False,
                "healthy": False,
                "version": None,
                "mode": mode,
                "isProduction": is_prod,
                "serverDisplay": display,
                "defaultModel": None,
                "authMode": self._auth_mode(),
                "arenaConnected": False,
                "opencodeConnected": False,
                "activeSessionsCount": 0,
                "runningTasksCount": 0,
                "lastCheckedAt": checked_at,
                "lastError": err_msg,
            }

    async def list_models_and_agents(self) -> Dict[str, Any]:
        base_url, _, display = self.resolve_base_url()
        if not base_url:
            raise AppException(status_code=503, code="OPENCODE_NOT_CONFIGURED", message="OpenCode server URL is not configured for production.")

        try:
            async with httpx.AsyncClient(**self._client_kwargs(base_url, timeout=12.0)) as client:
                r_prov, r_cfg, r_agent = await asyncio.gather(
                    client.get("/provider"),
                    client.get("/config"),
                    client.get("/agent"),
                )
                if r_prov.status_code >= 400:
                    raise AppException(
                        status_code=r_prov.status_code if r_prov.status_code in (401, 403) else 502,
                        code="OPENCODE_PROVIDER_ERROR",
                        message=f"OpenCode /provider returned HTTP {r_prov.status_code}",
                    )

                prov_json = r_prov.json()
                cfg_json = r_cfg.json() if r_cfg.status_code == 200 else {}
                agents_json = r_agent.json() if r_agent.status_code == 200 else []

                default_model_str = cfg_json.get("model") or "arena/coding-router-preview"
                connected_ids = set(prov_json.get("connected") or [])
                models: List[Dict[str, Any]] = []

                for prov in prov_json.get("all", []):
                    pid = prov.get("id")
                    if pid not in connected_ids and pid != "arena":
                        continue
                    pname = prov.get("name") or pid
                    pmodels = prov.get("models") or {}
                    for mid, mdata in pmodels.items():
                        full_id = f"{pid}/{mid}"
                        models.append({
                            "id": full_id,
                            "providerID": pid,
                            "modelID": mid,
                            "name": (mdata or {}).get("name") or mid,
                            "providerName": pname,
                            "isDefault": full_id == default_model_str,
                            "isArena": pid == "arena",
                        })

                models.sort(key=lambda m: (not m["isDefault"], not m["isArena"], m["providerID"], m["name"]))

                agents: List[Dict[str, Any]] = []
                if isinstance(agents_json, list):
                    for ag in agents_json:
                        if not isinstance(ag, dict):
                            continue
                        mode = ag.get("mode", "primary")
                        if mode in ("primary", "all") and ag.get("name") not in ("compaction", "title", "summary"):
                            agents.append({
                                "name": ag.get("name", "build"),
                                "mode": mode,
                                "description": (ag.get("description") or "")[:160],
                            })
                if not agents:
                    agents = [{"name": "build", "mode": "primary", "description": "Default primary coding agent"}]

                return {
                    "defaultModel": default_model_str,
                    "connectedProviders": sorted(connected_ids),
                    "models": models,
                    "agents": agents,
                }
        except AppException:
            raise
        except Exception as exc:
            err = f"Failed to load OpenCode models/agents ({display}): {_sanitize_text(exc)}"
            self._record_log("error", "models", err)
            raise AppException(status_code=502, code="OPENCODE_UPSTREAM_ERROR", message=err)

    async def list_sessions(self, directory: Optional[str] = None, limit: int = 40) -> Dict[str, Any]:
        base_url, _, _ = self.resolve_base_url()
        if not base_url:
            raise AppException(status_code=503, code="OPENCODE_NOT_CONFIGURED", message="OpenCode server URL is not configured for production.")

        target_dir = self._default_directory(directory)
        merged: Dict[str, Dict[str, Any]] = {}
        live_status: Dict[str, Any] = {}

        try:
            async with httpx.AsyncClient(**self._client_kwargs(base_url, timeout=12.0)) as client:
                calls = [client.get("/session", params={"limit": limit})]
                if target_dir:
                    calls.append(client.get("/session", params={"directory": target_dir, "limit": limit}))
                calls.append(client.get("/session/status"))

                responses = await asyncio.gather(*calls, return_exceptions=True)

                for res in responses[:-1]:
                    if isinstance(res, httpx.Response) and res.status_code == 200:
                        items = res.json()
                        if isinstance(items, list):
                            for s in items:
                                if isinstance(s, dict) and s.get("id"):
                                    merged[s["id"]] = s

                stat_res = responses[-1]
                if isinstance(stat_res, httpx.Response) and stat_res.status_code == 200:
                    sj = stat_res.json()
                    if isinstance(sj, dict):
                        live_status = sj

                sessions_out = []
                for sid, s in merged.items():
                    tinfo = s.get("time") or {}
                    updated = tinfo.get("updated") or tinfo.get("created") or 0
                    st = live_status.get(sid)
                    status_type = st.get("type") if isinstance(st, dict) else "idle"
                    if self._task_states.get(sid, {}).get("status") in ("running", "streaming") and status_type == "idle":
                        status_type = self._task_states[sid]["status"]

                    model_obj = s.get("model") or {}
                    model_str = f"{model_obj.get('providerID')}/{model_obj.get('modelID')}" if model_obj.get("providerID") and model_obj.get("modelID") else None

                    sessions_out.append({
                        "id": sid,
                        "slug": s.get("slug"),
                        "title": s.get("title") or sid,
                        "directory": s.get("directory"),
                        "agent": s.get("agent") or "build",
                        "model": model_str,
                        "version": s.get("version"),
                        "status": status_type,
                        "cost": s.get("cost", 0),
                        "tokens": s.get("tokens"),
                        "created": tinfo.get("created"),
                        "updated": updated,
                    })

                sessions_out.sort(key=lambda x: x.get("updated") or 0, reverse=True)
                return {
                    "workspaceDirectory": target_dir,
                    "sessions": sessions_out[:limit],
                }
        except AppException:
            raise
        except Exception as exc:
            err = f"Failed to retrieve OpenCode sessions: {_sanitize_text(exc)}"
            self._record_log("error", "sessions", err)
            raise AppException(status_code=502, code="OPENCODE_UPSTREAM_ERROR", message=err)

    async def create_session(
        self,
        title: Optional[str] = None,
        agent: Optional[str] = "build",
        provider_id: Optional[str] = None,
        model_id: Optional[str] = None,
        directory: Optional[str] = None,
    ) -> Dict[str, Any]:
        base_url, _, _ = self.resolve_base_url()
        if not base_url:
            raise AppException(status_code=503, code="OPENCODE_NOT_CONFIGURED", message="OpenCode server URL is not configured.")

        target_dir = self._default_directory(directory)
        params = {"directory": target_dir} if target_dir else {}
        body: Dict[str, Any] = {}
        if title:
            body["title"] = title
        if agent:
            body["agent"] = agent
        if provider_id and model_id:
            body["model"] = {"providerID": provider_id, "modelID": model_id}

        try:
            async with httpx.AsyncClient(**self._client_kwargs(base_url, timeout=15.0)) as client:
                r = await client.post("/session", params=params, json=body)
                if r.status_code not in (200, 201):
                    raise AppException(status_code=r.status_code, code="OPENCODE_CREATE_SESSION_FAILED", message=f"HTTP {r.status_code}: {_sanitize_text(r.text[:300])}")
                return r.json()
        except AppException:
            raise
        except Exception as exc:
            err = f"Failed to create OpenCode session: {_sanitize_text(exc)}"
            self._record_log("error", "sessions", err)
            raise AppException(status_code=502, code="OPENCODE_UPSTREAM_ERROR", message=err)

    def _normalize_message(self, raw_msg: Dict[str, Any]) -> Dict[str, Any]:
        info = raw_msg.get("info") or {}
        parts = raw_msg.get("parts") or []
        text_chunks: List[str] = []
        reasoning_chunks: List[str] = []
        tools: List[Dict[str, Any]] = []

        for pt in parts:
            if not isinstance(pt, dict):
                continue
            ptype = pt.get("type")
            if ptype == "text":
                text_chunks.append(pt.get("text") or "")
            elif ptype == "reasoning":
                reasoning_chunks.append(pt.get("text") or "")
            elif ptype == "tool":
                state = pt.get("state") or {}
                tools.append({
                    "tool": pt.get("tool") or "tool",
                    "status": state.get("status") or "completed",
                    "title": state.get("title") or pt.get("tool"),
                })

        err_obj = _sanitize_error_obj(info.get("error"))
        return {
            "id": info.get("id"),
            "role": info.get("role", "assistant"),
            "agent": info.get("agent") or info.get("mode"),
            "providerID": info.get("providerID") or (info.get("model") or {}).get("providerID"),
            "modelID": info.get("modelID") or (info.get("model") or {}).get("modelID"),
            "text": "\n".join(t for t in text_chunks if t).strip(),
            "reasoning": "\n".join(r for r in reasoning_chunks if r).strip(),
            "tools": tools,
            "tokens": info.get("tokens"),
            "cost": info.get("cost"),
            "error": err_obj,
            "time": info.get("time"),
        }

    async def get_session_detail(self, session_id: str, directory: Optional[str] = None) -> Dict[str, Any]:
        sid = self._validate_session_id(session_id)
        base_url, _, _ = self.resolve_base_url()
        if not base_url:
            raise AppException(status_code=503, code="OPENCODE_NOT_CONFIGURED", message="OpenCode server URL is not configured.")

        target_dir = self._default_directory(directory)
        params_candidates = [{"directory": target_dir}, {}] if target_dir else [{}]

        try:
            async with httpx.AsyncClient(**self._client_kwargs(base_url, timeout=15.0)) as client:
                session_obj = None
                used_params: Dict[str, Any] = {}
                for prm in params_candidates:
                    r_ses = await client.get(f"/session/{sid}", params=prm)
                    if r_ses.status_code == 200:
                        session_obj = r_ses.json()
                        used_params = prm
                        break

                if not session_obj:
                    raise AppException(status_code=404, code="SESSION_NOT_FOUND", message=f"OpenCode session '{sid}' was not found.")

                # Prefer session's own directory if present
                msg_params = {"directory": session_obj["directory"]} if session_obj.get("directory") else used_params
                r_msgs, r_stat = await asyncio.gather(
                    client.get(f"/session/{sid}/message", params=msg_params),
                    client.get("/session/status", params=msg_params),
                    return_exceptions=True,
                )

                raw_msgs = r_msgs.json() if isinstance(r_msgs, httpx.Response) and r_msgs.status_code == 200 else []
                normalized_msgs = [self._normalize_message(m) for m in raw_msgs if isinstance(m, dict)]

                live_stat = "idle"
                if isinstance(r_stat, httpx.Response) and r_stat.status_code == 200:
                    st_map = r_stat.json()
                    if isinstance(st_map, dict) and isinstance(st_map.get(sid), dict):
                        live_stat = st_map[sid].get("type", "idle")

                for nm in normalized_msgs[-5:]:
                    if nm.get("error"):
                        self._record_log(
                            "error",
                            "session_message",
                            nm["error"].get("message", "Upstream provider error"),
                            session_id=sid,
                            status_code=nm["error"].get("statusCode"),
                        )

                return {
                    "session": session_obj,
                    "status": live_stat,
                    "executionState": self._task_states.get(sid, {"status": live_stat}),
                    "messages": normalized_msgs,
                }
        except AppException:
            raise
        except Exception as exc:
            err = f"Failed to retrieve OpenCode session '{sid}': {_sanitize_text(exc)}"
            self._record_log("error", "sessions", err, session_id=sid)
            raise AppException(status_code=502, code="OPENCODE_UPSTREAM_ERROR", message=err)

    async def send_prompt(
        self,
        session_id: str,
        prompt: str,
        provider_id: Optional[str] = None,
        model_id: Optional[str] = None,
        agent: Optional[str] = None,
        directory: Optional[str] = None,
        system: Optional[str] = None,
    ) -> Dict[str, Any]:
        sid = self._validate_session_id(session_id)
        base_url, _, _ = self.resolve_base_url()
        if not base_url:
            raise AppException(status_code=503, code="OPENCODE_NOT_CONFIGURED", message="OpenCode server URL is not configured.")

        target_dir = self._default_directory(directory)
        params = {"directory": target_dir} if target_dir else {}
        body: Dict[str, Any] = {
            "parts": [{"type": "text", "text": prompt}],
        }
        if provider_id and model_id:
            body["model"] = {"providerID": provider_id, "modelID": model_id}
        if agent:
            body["agent"] = agent
        if system:
            body["system"] = system

        self._task_states[sid] = {"status": "running", "startedAt": _now_iso(), "model": f"{provider_id}/{model_id}" if provider_id else None}

        try:
            async with httpx.AsyncClient(**self._client_kwargs(base_url)) as client:
                # Match directory with session's own directory if session exists globally
                r_ses = await client.get(f"/session/{sid}", params=params)
                if r_ses.status_code != 200 and params:
                    r_ses = await client.get(f"/session/{sid}")
                    if r_ses.status_code == 200:
                        params = {"directory": r_ses.json()["directory"]} if r_ses.json().get("directory") else {}
                elif r_ses.status_code == 200 and r_ses.json().get("directory"):
                    params = {"directory": r_ses.json()["directory"]}

                r = await client.post(f"/session/{sid}/message", params=params, json=body)
                if r.status_code not in (200, 201):
                    err = f"OpenCode prompt failed (HTTP {r.status_code}): {_sanitize_text(r.text[:400])}"
                    self._record_log("error", "prompt", err, session_id=sid, status_code=r.status_code)
                    self._task_states[sid] = {"status": "error", "updatedAt": _now_iso(), "error": err}
                    raise AppException(status_code=r.status_code, code="OPENCODE_PROMPT_FAILED", message=err)

                raw = r.json()
                normalized = self._normalize_message(raw if isinstance(raw, dict) else {})
                if normalized.get("error"):
                    err_msg = normalized["error"].get("message", "Provider error")
                    sc = normalized["error"].get("statusCode")
                    self._record_log("error", "provider", err_msg, session_id=sid, status_code=sc)
                    self._task_states[sid] = {"status": "error", "updatedAt": _now_iso(), "error": err_msg}
                else:
                    self._task_states[sid] = {"status": "idle", "updatedAt": _now_iso()}

                return normalized
        except AppException:
            raise
        except Exception as exc:
            err = f"Prompt execution error: {_sanitize_text(exc)}"
            self._record_log("error", "prompt", err, session_id=sid)
            self._task_states[sid] = {"status": "error", "updatedAt": _now_iso(), "error": err}
            raise AppException(status_code=502, code="OPENCODE_UPSTREAM_ERROR", message=err)

    async def stream_prompt(
        self,
        session_id: str,
        prompt: str,
        provider_id: Optional[str] = None,
        model_id: Optional[str] = None,
        agent: Optional[str] = None,
        directory: Optional[str] = None,
        system: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        sid = self._validate_session_id(session_id)
        base_url, _, _ = self.resolve_base_url()
        if not base_url:
            yield f"data: {json.dumps({'type': 'error', 'message': 'OpenCode server URL is not configured for production.'})}\n\n"
            return

        target_dir = self._default_directory(directory)
        params = {"directory": target_dir} if target_dir else {}
        body: Dict[str, Any] = {
            "parts": [{"type": "text", "text": prompt}],
        }
        if provider_id and model_id:
            body["model"] = {"providerID": provider_id, "modelID": model_id}
        if agent:
            body["agent"] = agent
        if system:
            body["system"] = system

        self._task_states[sid] = {
            "status": "streaming",
            "startedAt": _now_iso(),
            "model": f"{provider_id}/{model_id}" if provider_id else None,
        }

        def sse(payload: Dict[str, Any]) -> str:
            return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

        try:
            async with httpx.AsyncClient(**self._client_kwargs(base_url, timeout=None)) as client:
                # Resolve exact directory of session so /event stream matches cleanly
                r_ses = await client.get(f"/session/{sid}", params=params, timeout=10.0)
                if r_ses.status_code != 200 and params:
                    r_ses = await client.get(f"/session/{sid}", timeout=10.0)
                if r_ses.status_code == 200 and r_ses.json().get("directory"):
                    params = {"directory": r_ses.json()["directory"]}

                yield sse({"type": "status", "status": "connecting", "sessionId": sid})

                async with client.stream("GET", "/event", params=params) as stream:
                    if stream.status_code != 200:
                        err = f"Failed to subscribe to OpenCode event stream (HTTP {stream.status_code})"
                        self._record_log("error", "stream", err, session_id=sid, status_code=stream.status_code)
                        self._task_states[sid] = {"status": "error", "updatedAt": _now_iso(), "error": err}
                        yield sse({"type": "error", "message": err})
                        return

                    # Dispatch prompt_async shortly after /event subscription is open
                    async def dispatch_prompt() -> Optional[str]:
                        await asyncio.sleep(0.15)
                        r_p = await client.post(f"/session/{sid}/prompt_async", params=params, json=body, timeout=15.0)
                        if r_p.status_code not in (200, 202, 204):
                            return f"HTTP {r_p.status_code}: {_sanitize_text(r_p.text[:300])}"
                        return None

                    dispatch_task = asyncio.create_task(dispatch_prompt())
                    seen_err: Optional[str] = None
                    active_assistant_msg_ids: set[str] = set()

                    async for line in stream.aiter_lines():
                        if dispatch_task.done():
                            disp_err = dispatch_task.result()
                            if disp_err:
                                self._record_log("error", "prompt_async", disp_err, session_id=sid)
                                self._task_states[sid] = {"status": "error", "updatedAt": _now_iso(), "error": disp_err}
                                yield sse({"type": "error", "message": disp_err})
                                return

                        if not line or not line.startswith("data:"):
                            continue

                        raw_json = line[5:].strip()
                        try:
                            ev = json.loads(raw_json)
                        except Exception:
                            continue

                        etype = ev.get("type")
                        props = ev.get("properties") or {}
                        ev_sid = (
                            props.get("sessionID")
                            or (props.get("part") or {}).get("sessionID")
                            or (props.get("info") or {}).get("sessionID")
                        )

                        if etype == "server.connected":
                            yield sse({"type": "status", "status": "streaming", "sessionId": sid})
                            continue

                        if ev_sid != sid:
                            continue

                        if etype == "session.status":
                            st_type = (props.get("status") or {}).get("type", "busy")
                            self._task_states[sid]["status"] = "streaming" if st_type == "busy" else st_type
                            yield sse({"type": "status", "status": st_type, "sessionId": sid})

                        elif etype == "message.updated":
                            info = props.get("info") or {}
                            if info.get("role") == "assistant" and info.get("id"):
                                active_assistant_msg_ids.add(info["id"])
                            if info.get("error"):
                                sanitized = _sanitize_error_obj(info["error"]) or {}
                                err_msg = sanitized.get("message") or "Upstream AI provider error"
                                seen_err = err_msg
                                self._record_log("error", "stream_provider", err_msg, session_id=sid, status_code=sanitized.get("statusCode"))
                                yield sse({"type": "error", "message": err_msg, "error": sanitized})

                        elif etype == "message.part.delta":
                            msg_id = props.get("messageID")
                            if not active_assistant_msg_ids or msg_id in active_assistant_msg_ids:
                                yield sse({
                                    "type": "delta",
                                    "messageId": msg_id,
                                    "partId": props.get("partID"),
                                    "field": props.get("field", "text"),
                                    "delta": props.get("delta", ""),
                                })

                        elif etype == "message.part.updated":
                            part = props.get("part") or {}
                            msg_id = part.get("messageID")
                            ptype = part.get("type")
                            if msg_id and active_assistant_msg_ids and msg_id not in active_assistant_msg_ids:
                                continue
                            if ptype == "tool":
                                st = part.get("state") or {}
                                yield sse({
                                    "type": "tool",
                                    "tool": part.get("tool", "tool"),
                                    "status": st.get("status", "running"),
                                    "title": st.get("title") or part.get("tool"),
                                })
                            elif ptype == "step-finish":
                                yield sse({
                                    "type": "step_finish",
                                    "reason": part.get("reason"),
                                    "tokens": part.get("tokens"),
                                    "cost": part.get("cost"),
                                })

                        elif etype == "session.error":
                            err_obj = _sanitize_error_obj(props.get("error") or props) or {}
                            err_msg = err_obj.get("message") or "OpenCode session error"
                            seen_err = err_msg
                            self._record_log("error", "session_error", err_msg, session_id=sid, status_code=err_obj.get("statusCode"))
                            self._task_states[sid] = {"status": "error", "updatedAt": _now_iso(), "error": err_msg}
                            yield sse({"type": "error", "message": err_msg, "error": err_obj})
                            break

                        elif etype == "session.idle":
                            if not dispatch_task.done():
                                await dispatch_task
                            self._task_states[sid] = {
                                "status": "error" if seen_err else "idle",
                                "updatedAt": _now_iso(),
                            }
                            yield sse({"type": "done", "sessionId": sid, "hasError": bool(seen_err)})
                            break

        except asyncio.CancelledError:
            self._task_states[sid] = {"status": "aborted", "updatedAt": _now_iso()}
            raise
        except Exception as exc:
            err = f"Streaming connection error: {_sanitize_text(exc)}"
            self._record_log("error", "stream", err, session_id=sid)
            self._task_states[sid] = {"status": "error", "updatedAt": _now_iso(), "error": err}
            yield sse({"type": "error", "message": err})

    async def abort_session(self, session_id: str, directory: Optional[str] = None) -> Dict[str, Any]:
        sid = self._validate_session_id(session_id)
        base_url, _, _ = self.resolve_base_url()
        if not base_url:
            raise AppException(status_code=503, code="OPENCODE_NOT_CONFIGURED", message="OpenCode server URL is not configured.")

        target_dir = self._default_directory(directory)
        params = {"directory": target_dir} if target_dir else {}
        try:
            async with httpx.AsyncClient(**self._client_kwargs(base_url, timeout=10.0)) as client:
                r_ses = await client.get(f"/session/{sid}", params=params)
                if r_ses.status_code == 200 and r_ses.json().get("directory"):
                    params = {"directory": r_ses.json()["directory"]}
                r_ab = await client.post(f"/session/{sid}/abort", params=params)
                aborted = r_ab.status_code == 200
                self._task_states[sid] = {"status": "aborted", "updatedAt": _now_iso()}
                self._record_log("warning", "abort", f"Execution aborted by user for session {sid}", session_id=sid)
                return {"sessionId": sid, "aborted": aborted, "statusCode": r_ab.status_code}
        except Exception as exc:
            err = f"Failed to abort OpenCode session '{sid}': {_sanitize_text(exc)}"
            self._record_log("error", "abort", err, session_id=sid)
            raise AppException(status_code=502, code="OPENCODE_UPSTREAM_ERROR", message=err)


opencode_service = OpenCodeArenaService()
