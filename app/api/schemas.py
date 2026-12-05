"""Shared HTTP request/response models; update api-contract.md alongside changes."""
from datetime import date
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.contracts import RunStatus, Step


class ErrorResponse(BaseModel):
    detail: str | list[dict[str, Any]]


class RunRequest(BaseModel):
    upload_id: UUID


class RunAccepted(BaseModel):
    run_id: UUID
    status: RunStatus


class RunResponse(RunAccepted):
    upload_id: UUID
    current_step: Step
    started_at: str
    finished_at: str | None
    stats: dict[str, Any]
    error: str | None
    artifacts_ready: bool


class UploadResponse(BaseModel):
    upload_id: UUID
    rows: int
    preview: list[dict[str, Any]]


class HealthResponse(BaseModel):
    databases: dict[str, str]
    schema_status: dict[str, str] = Field(alias="schema")
    ready: bool


class StudentResponse(BaseModel):
    student_code: str
    full_name: str
    birth_date: date
    email: str


class PaymentResponse(BaseModel):
    payment_id: str
    student_code: str
    amount: str
    payment_date: date
