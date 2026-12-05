r"""
backend/app/api/v1/opencode.py — OpenCode Arena Integration Router for AUTOPILOT AI

Provides authenticated multi-tenant endpoints for controlling OpenCode Arena directly
from the AUTOPILOT dashboard without exposing OpenCode credentials to the browser.
"""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

from ...schemas.common import ApiResponse
from ...schemas.opencode import OpenCodeCreateSessionRequest, OpenCodePromptRequest
from ...services.opencode_service import opencode_service
from ..dependencies import TenantContext, get_current_tenant_context

router = APIRouter(prefix="/opencode", tags=["OpenCode Arena"])


@router.get("/status", response_model=ApiResponse[Dict[str, Any]])
async def get_opencode_status(ctx: TenantContext = Depends(get_current_tenant_context)):
    """Returns real-time OpenCode Arena connectivity, version, provider health, and execution counts."""
    status_data = await opencode_service.get_status()
    return ApiResponse(success=True, data=status_data)


@router.get("/models", response_model=ApiResponse[Dict[str, Any]])
async def list_opencode_models(ctx: TenantContext = Depends(get_current_tenant_context)):
    """Lists available OpenCode & Arena models and primary agents."""
    data = await opencode_service.list_models_and_agents()
    return ApiResponse(success=True, data=data)


@router.get("/sessions", response_model=ApiResponse[Dict[str, Any]])
async def list_opencode_sessions(
    directory: Optional[str] = Query(None),
    limit: int = Query(40, ge=1, le=100),
    ctx: TenantContext = Depends(get_current_tenant_context),
):
    """Lists existing OpenCode Arena sessions along with live busy/idle execution status."""
    data = await opencode_service.list_sessions(directory=directory, limit=limit)
    return ApiResponse(success=True, data=data)


@router.post("/sessions", response_model=ApiResponse[Dict[str, Any]])
async def create_opencode_session(
    req: OpenCodeCreateSessionRequest,
    ctx: TenantContext = Depends(get_current_tenant_context),
):
    """Creates a new OpenCode Arena session."""
    data = await opencode_service.create_session(
        title=req.title,
        agent=req.agent,
        provider_id=req.providerID,
        model_id=req.modelID,
        directory=req.directory,
    )
    return ApiResponse(success=True, data=data)


@router.get("/sessions/{session_id}", response_model=ApiResponse[Dict[str, Any]])
async def get_opencode_session(
    session_id: str,
    directory: Optional[str] = Query(None),
    ctx: TenantContext = Depends(get_current_tenant_context),
):
    """Retrieves an OpenCode session and its normalized conversation history."""
    data = await opencode_service.get_session_detail(session_id, directory=directory)
    return ApiResponse(success=True, data=data)


@router.post("/sessions/{session_id}/prompt", response_model=ApiResponse[Dict[str, Any]])
async def send_opencode_prompt(
    session_id: str,
    req: OpenCodePromptRequest,
    ctx: TenantContext = Depends(get_current_tenant_context),
):
    """Submits a prompt synchronously to an OpenCode Arena session and returns the completed response."""
    data = await opencode_service.send_prompt(
        session_id=session_id,
        prompt=req.prompt,
        provider_id=req.providerID,
        model_id=req.modelID,
        agent=req.agent,
        directory=req.directory,
        system=req.system,
    )
    return ApiResponse(success=True, data=data)


@router.post("/sessions/{session_id}/stream")
async def stream_opencode_prompt(
    session_id: str,
    req: OpenCodePromptRequest,
    ctx: TenantContext = Depends(get_current_tenant_context),
):
    """Submits a prompt and streams real-time SSE response deltas, tool events, and status from OpenCode."""
    return StreamingResponse(
        opencode_service.stream_prompt(
            session_id=session_id,
            prompt=req.prompt,
            provider_id=req.providerID,
            model_id=req.modelID,
            agent=req.agent,
            directory=req.directory,
            system=req.system,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/sessions/{session_id}/abort", response_model=ApiResponse[Dict[str, Any]])
async def abort_opencode_session(
    session_id: str,
    directory: Optional[str] = Query(None),
    ctx: TenantContext = Depends(get_current_tenant_context),
):
    """Stops ongoing execution in an active OpenCode Arena session."""
    data = await opencode_service.abort_session(session_id, directory=directory)
    return ApiResponse(success=True, data=data)


@router.get("/logs", response_model=ApiResponse[Dict[str, Any]])
async def get_opencode_logs(
    limit: int = Query(50, ge=1, le=150),
    ctx: TenantContext = Depends(get_current_tenant_context),
):
    """Returns sanitized OpenCode connection & execution error logs and task states."""
    return ApiResponse(success=True, data=opencode_service.get_logs(limit=limit))


@router.delete("/logs", response_model=ApiResponse[Dict[str, Any]])
async def clear_opencode_logs(ctx: TenantContext = Depends(get_current_tenant_context)):
    """Clears in-memory OpenCode error log buffer."""
    cleared = opencode_service.clear_logs()
    return ApiResponse(success=True, data={"cleared": cleared})
