"""Shared Pydantic response schemas."""

from datetime import datetime, timezone
from typing import Generic, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ResponseMeta(BaseModel):
    """Metadata attached to every API response for transparency and debugging."""

    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_sample_data: bool = Field(
        default=True,
        description="Indicates whether the workspace uses fictional Phase 2 sample data.",
    )
    data_notice: str = Field(
        default="Local SQLite database seeded with fictional sample data. Not real business metrics.",
        description="Human-readable notice clarifying data provenance.",
    )
    api_version: str = "0.2.0"


class ApiResponse(BaseModel, Generic[T]):
    """Consistent success envelope for REST endpoints."""

    success: bool = True
    data: T
    meta: ResponseMeta = Field(default_factory=ResponseMeta)


class HealthStatus(BaseModel):
    """Health check payload for local monitoring and future Cloud Run probes."""

    status: str = "ok"
    service: str
    version: str
    environment: str
    data_mode: str
    database_dialect: str = "sqlite"
    database_connected: bool = True
    ai_connected: bool = False
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class PaginatedMeta(ResponseMeta):
    """Metadata including collection count for list endpoints."""

    total: int
    filtered: Optional[int] = None


class PaginatedApiResponse(BaseModel, Generic[T]):
    """Consistent success envelope for collection endpoints with count metadata."""

    success: bool = True
    data: T
    meta: PaginatedMeta
