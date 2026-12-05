r"""
backend/app/schemas/opencode.py — Pydantic Schemas for OpenCode Arena Integration
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class OpenCodeCreateSessionRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=200)
    agent: Optional[str] = Field(default="build", max_length=64)
    providerID: Optional[str] = Field(default=None, max_length=64)
    modelID: Optional[str] = Field(default=None, max_length=128)
    directory: Optional[str] = Field(default=None, max_length=500)


class OpenCodePromptRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=50000)
    providerID: Optional[str] = Field(default=None, max_length=64)
    modelID: Optional[str] = Field(default=None, max_length=128)
    agent: Optional[str] = Field(default=None, max_length=64)
    directory: Optional[str] = Field(default=None, max_length=500)
    system: Optional[str] = Field(default=None, max_length=10000)


class OpenCodeModelInfo(BaseModel):
    id: str
    providerID: str
    modelID: str
    name: str
    providerName: str
    isDefault: bool = False
    isArena: bool = False


class OpenCodeAgentInfo(BaseModel):
    name: str
    mode: str = "primary"
    description: str = ""


class OpenCodeStatusResponse(BaseModel):
    configured: bool
    connected: bool
    healthy: bool = False
    version: Optional[str] = None
    mode: str = "unconfigured"  # local | remote | unconfigured
    isProduction: bool = False
    serverDisplay: Optional[str] = None
    defaultModel: Optional[str] = None
    authMode: str = "none"
    arenaConnected: bool = False
    opencodeConnected: bool = False
    activeSessionsCount: int = 0
    runningTasksCount: int = 0
    lastCheckedAt: str
    lastError: Optional[str] = None
