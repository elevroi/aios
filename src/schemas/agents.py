"""
Pydantic v2 schemas for Agent Management API.

Story 1.1 - Task 3: Request/Response schemas with validators.
Aligned with the database schema in:
  supabase/migrations/20260214100000_agent_management_schema.sql
"""

from __future__ import annotations

import re
from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


# ============================================================
# Enums (match CHECK constraints in migration)
# ============================================================


class AgentCategory(StrEnum):
    ATENDIMENTO = "atendimento"
    TRIAGEM = "triagem"
    ONBOARDING = "onboarding"
    SUPORTE = "suporte"
    CONTEUDO = "conteudo"
    CUSTOM = "custom"


class AgentStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    ARCHIVED = "archived"


class Tone(StrEnum):
    FORMAL = "formal"
    CASUAL = "casual"
    PROFESSIONAL = "professional"
    TECHNICAL = "technical"


class ModelStrategy(StrEnum):
    QUALITY = "quality"
    SPEED = "speed"
    COST = "cost"


class ChannelType(StrEnum):
    CHAT_WIDGET = "chat_widget"
    WHATSAPP = "whatsapp"
    EMAIL = "email"


class DocFileType(StrEnum):
    PDF = "pdf"
    TXT = "txt"
    MD = "md"
    CSV = "csv"


# ============================================================
# Shared validators / mixins
# ============================================================

SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_NAME_LENGTH = 100
MAX_SLUG_LENGTH = 100
MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB


# ============================================================
# Request Schemas
# ============================================================


class AgentCreateRequest(BaseModel):
    """Request body for POST /api/v1/agents."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(
        ...,
        min_length=1,
        max_length=MAX_NAME_LENGTH,
        description="Human-readable agent name",
    )
    slug: str | None = Field(
        default=None,
        max_length=MAX_SLUG_LENGTH,
        description="URL-safe slug. Auto-generated from name if omitted.",
    )
    category: AgentCategory = Field(
        ...,
        description="Agent category (must be a valid enum value)",
    )
    template_id: str | None = Field(
        default=None,
        max_length=100,
        description="Template ID to apply config defaults from",
    )
    avatar_url: str | None = Field(
        default=None,
        description="URL to agent avatar image",
    )

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str | None) -> str | None:
        if v is not None and not SLUG_PATTERN.match(v):
            msg = "Slug must be lowercase alphanumeric with hyphens only (e.g. 'my-agent')"
            raise ValueError(msg)
        return v

    @model_validator(mode="after")
    def auto_generate_slug(self) -> "AgentCreateRequest":
        if self.slug is None:
            self.slug = re.sub(r"[^a-z0-9]+", "-", self.name.lower()).strip("-")
        return self


class AgentUpdateRequest(BaseModel):
    """Request body for PUT /api/v1/agents/{id}."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=MAX_NAME_LENGTH,
    )
    slug: str | None = Field(
        default=None,
        max_length=MAX_SLUG_LENGTH,
    )
    status: AgentStatus | None = None
    avatar_url: str | None = None
    category: AgentCategory | None = None

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str | None) -> str | None:
        if v is not None and not SLUG_PATTERN.match(v):
            msg = "Slug must be lowercase alphanumeric with hyphens only"
            raise ValueError(msg)
        return v


class AgentConfigUpdateRequest(BaseModel):
    """Request body for PUT /api/v1/agents/{id}/config."""

    model_config = ConfigDict(str_strip_whitespace=True)

    tone: Tone | None = None
    language: str | None = Field(
        default=None,
        max_length=10,
        description="BCP-47 language tag (e.g. 'pt-BR')",
    )
    system_prompt: str | None = None
    instructions: list[str] | None = None
    greeting_message: str | None = None
    fallback_message: str | None = None
    max_turns: int | None = Field(
        default=None,
        gt=0,
        le=100,
        description="Maximum conversation turns",
    )
    model_strategy: ModelStrategy | None = None
    temperature: float | None = Field(
        default=None,
        ge=0.0,
        le=2.0,
        description="LLM temperature (0.0 to 2.0)",
    )
    enabled_tools: list[str] | None = None
    tools_config: dict[str, Any] | None = None
    guardrails: dict[str, Any] | None = None
    handoff_rules: dict[str, Any] | None = None
    token_budget_daily: int | None = Field(
        default=None,
        gt=0,
        description="Daily token budget (must be positive)",
    )


# ============================================================
# Response Schemas
# ============================================================


class AgentConfigResponse(BaseModel):
    """Response for GET /api/v1/agents/{id}/config."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    agent_id: UUID
    organization_id: UUID
    tone: Tone
    language: str
    system_prompt: str | None = None
    instructions: list[str] | None = None
    greeting_message: str | None = None
    fallback_message: str | None = None
    max_turns: int
    model_strategy: ModelStrategy
    temperature: float
    enabled_tools: list[str]
    tools_config: dict[str, Any]
    guardrails: dict[str, Any]
    handoff_rules: dict[str, Any]
    token_budget_daily: int
    created_at: datetime
    updated_at: datetime


class AgentConfigSummary(BaseModel):
    """Abbreviated config included in AgentResponse."""

    model_config = ConfigDict(from_attributes=True)

    tone: Tone
    language: str
    model_strategy: ModelStrategy
    temperature: float
    max_turns: int
    token_budget_daily: int
    enabled_tools: list[str]


class AgentResponse(BaseModel):
    """Response for GET /api/v1/agents/{id} and list items."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    created_by: UUID
    name: str
    slug: str
    category: AgentCategory
    template_id: str | None = None
    status: AgentStatus
    avatar_url: str | None = None
    version: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None
    config: AgentConfigSummary | None = None


class PaginationMeta(BaseModel):
    """Pagination metadata for list endpoints."""

    total: int
    page: int
    page_size: int
    total_pages: int


class AgentListResponse(BaseModel):
    """Response for GET /api/v1/agents (paginated)."""

    data: list[AgentResponse]
    meta: PaginationMeta
