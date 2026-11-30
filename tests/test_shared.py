from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine, inspect, select, text

from app.config import PROJECT_ROOT, Settings
from app.db.migrate import upgrade_schema
from app.db.models import ETLRun, PipelineLock, Student
from app.etl.runner import PipelineBusy, create_run, recover_interrupted
from app.main import create_app


def test_settings_paths_and_limits():
    settings = Settings(_env_file=None, storage_dir="storage")
    assert settings.storage_dir == PROJECT_ROOT / "storage"
    with pytest.raises(ValidationError):
        Settings(_env_file=None, max_upload_bytes=0)
    with pytest.raises(ValidationError):
        Settings(_env_file=None, log_level="typo")


def test_legacy_schema_adoption_preserves_data(environment):
    _, db = environment
    with db.sessions.begin() as session:
        session.add(Student(student_code="SV001", full_name="Synthetic", birth_date=date(2004, 1, 1),
                            email="a@example.test", source_updated_at=datetime(2026, 1, 1)))
    with db.target.begin() as connection:
        connection.execute(text("DROP TABLE alembic_version"))
    upgrade_schema(db.target)
    upgrade_schema(db.target)  # Applying the same migration is idempotent.
    with db.sessions() as session:
        assert session.get(Student, "SV001").full_name == "Synthetic"
        assert session.scalar(text("SELECT version_num FROM alembic_version")) == "0001"


def test_mismatched_legacy_schema_stops_without_deleting_data(tmp_path):
    engine = create_engine(f"sqlite:///{(tmp_path / 'legacy.db').as_posix()}")
    try:
        with engine.begin() as connection:
            connection.execute(text("CREATE TABLE students (student_code TEXT PRIMARY KEY)"))
            connection.execute(text("INSERT INTO students VALUES ('KEEP_ME')"))
        with pytest.raises(RuntimeError, match="Schema cũ khác"):
            upgrade_schema(engine)
        with engine.connect() as connection:
            assert connection.scalar(text("SELECT student_code FROM students")) == "KEEP_ME"
            assert "alembic_version" not in inspect(connection).get_table_names()
    finally:
        engine.dispose()


def test_readiness_detects_uninitialized_lock_and_missing_source_table(environment):
    settings, db = environment
    with TestClient(create_app(settings, db)) as client:
        assert client.get("/api/health").json()["ready"] is True
        with db.target.begin() as connection:
            connection.execute(text("DELETE FROM etl_locks"))
        assert client.get("/api/health").json()["schema"]["target"] == "needs_initialization"
        with db.source.begin() as connection:
            connection.execute(text("DROP TABLE payments_source"))
        health = client.get("/api/health").json()
        assert health["databases"]["source"] == "connected"
        assert health["ready"] is False


def test_mysql_simultaneous_requests_only_create_one_run(environment):
    _, db = environment
    if db.target.dialect.name != "mysql":
        pytest.skip("SELECT FOR UPDATE concurrency must be verified on MySQL.")
    barrier = Barrier(2)

    def attempt():
        barrier.wait(timeout=5)
        try:
            return create_run(db, "00000000-0000-0000-0000-000000000000")
        except PipelineBusy:
            return "busy"

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(attempt) for _ in range(2)]
        results = [future.result(timeout=15) for future in futures]
    assert results.count("busy") == 1
    with db.sessions() as session:
        assert session.get(PipelineLock, 1).active_run_id in results


def test_restart_during_artifact_export_preserves_committed_status(environment):
    settings, db = environment
    run_id = create_run(db, "00000000-0000-0000-0000-000000000000")
    with db.sessions.begin() as session:
        session.get(ETLRun, run_id).status = "completed"
    recover_interrupted(db, settings)
    with db.sessions() as session:
        run = session.get(ETLRun, run_id)
        assert run.status == "completed"
        assert "commit" in run.error
        assert session.get(PipelineLock, 1).active_run_id is None
