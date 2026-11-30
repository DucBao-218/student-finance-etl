from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Integer, JSON, Numeric, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.contracts import RunStatus, Step

def utcnow() -> datetime:
    # UTC without offset in DATETIME; API serializes with an explicit UTC suffix.
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class Student(Base):
    __tablename__ = "students"
    student_code: Mapped[str] = mapped_column(String(20), primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200))
    birth_date: Mapped[date] = mapped_column(Date)
    email: Mapped[str] = mapped_column(String(254))
    source_updated_at: Mapped[datetime] = mapped_column(DateTime)


class Payment(Base):
    __tablename__ = "payments"
    payment_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    student_code: Mapped[str] = mapped_column(ForeignKey("students.student_code"))
    amount: Mapped[Decimal] = mapped_column(Numeric(15, 2))
    payment_date: Mapped[date] = mapped_column(Date)
    source_updated_at: Mapped[datetime] = mapped_column(DateTime)


class ETLRun(Base):
    __tablename__ = "etl_runs"
    run_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    upload_id: Mapped[str] = mapped_column(String(36))
    status: Mapped[str] = mapped_column(String(20), default=RunStatus.QUEUED)
    current_step: Mapped[str] = mapped_column(String(20), default=Step.QUEUED)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)
    stats: Mapped[dict] = mapped_column(JSON, default=dict)
    error: Mapped[str | None] = mapped_column(Text)


class PipelineLock(Base):
    __tablename__ = "etl_locks"
    lock_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    active_run_id: Mapped[str | None] = mapped_column(String(36))


class Rejection(Base):
    __tablename__ = "etl_rejections"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("etl_runs.run_id"), index=True)
    source: Mapped[str] = mapped_column(String(20))
    source_row: Mapped[str] = mapped_column(String(80))
    raw_data: Mapped[dict] = mapped_column(JSON)
    error_code: Mapped[str] = mapped_column(String(40))
    reason: Mapped[str] = mapped_column(Text)


class LoadResult(Base):
    __tablename__ = "etl_load_results"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("etl_runs.run_id"), index=True)
    entity: Mapped[str] = mapped_column(String(20))
    business_key: Mapped[str] = mapped_column(String(40))
    action: Mapped[str] = mapped_column(String(30))
