"""Shared ETL boundaries. Changes require coordination across the three roles."""
from enum import StrEnum
from typing import Any, TypedDict

STUDENT_COLUMNS = ("student_code", "full_name", "birth_date", "email", "updated_at")
PAYMENT_COLUMNS = ("payment_id", "student_code", "amount", "payment_date", "updated_at")


class Source(StrEnum):
    STUDENTS = "students"
    PAYMENTS = "payments"


class RunStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    INTERRUPTED = "interrupted"


class Step(StrEnum):
    QUEUED = "queued"
    EXTRACT = "extract"
    TRANSFORM = "transform"
    LOAD = "load"
    COMPLETED = "completed"


class Action(StrEnum):
    INSERTED = "inserted"
    UPDATED = "updated"
    VERSION_ONLY = "version_only"
    UNCHANGED = "unchanged"
    STALE = "stale"
    CONFLICT = "conflict"
    REJECTED = "rejected"


class RawRecord(TypedDict):
    source_row: str
    data: dict[str, Any]


class CleanRecord(TypedDict):
    source_row: str
    raw_data: dict[str, Any]
    data: dict[str, Any]  # Target field names; date/datetime/Decimal remain typed here.


class RejectedRecord(TypedDict):
    source: str
    source_row: str
    raw_data: dict[str, Any]
    error_code: str
    reason: str


class LoadAction(TypedDict):
    entity: str
    business_key: str
    action: str
