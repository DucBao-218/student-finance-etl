import csv
from pathlib import Path
from uuid import uuid4

from sqlalchemy import create_engine, text

from app.db.models import ETLRun
from app.etl.extract import extract_payments, extract_students
from app.etl.runner import create_run, run_pipeline, target_snapshot


def prepare(settings):
    upload_id = str(uuid4())
    path = settings.storage_dir / "uploads" / f"{upload_id}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(Path("data/samples/students.csv").read_bytes())
    return upload_id, path


def execute(settings, db, upload_id):
    run_id = create_run(db, upload_id)
    run_pipeline(db, settings, run_id)
    with db.sessions() as session:
        return session.get(ETLRun, run_id)


def test_extract_retains_dirty_rows_and_manifest_matches_all_rejections(environment):
    settings, db = environment
    upload_id, path = prepare(settings)
    students, payments = extract_students(path), extract_payments(db.source)
    original_csv = path.read_bytes()
    assert len(students) == len(payments) == 60
    assert students[0]["data"] == students[50]["data"]  # Duplicate stays in Extract.
    assert students[52]["data"]["birth_date"] == "31/02/2004"
    assert next(p for p in payments if p["source_row"] == "PAY010")["data"]["amount"] == "-100"
    run = execute(settings, db, upload_id)
    assert run.status == "completed", run.error
    from app.db.models import Rejection
    from sqlalchemy import select
    with Path("data/expected/record-outcomes.csv").open(encoding="utf-8") as stream:
        expected_rows = list(csv.DictReader(stream))
    expected = {(r["source"], r["source_row"], r["expected_error"]) for r in expected_rows if r["expected_outcome"] == "rejected"}
    with db.sessions() as session:
        actual_rows = list(session.scalars(select(Rejection).where(Rejection.run_id == run.run_id)))
    assert {(r.source, r.source_row, r.error_code) for r in actual_rows} == expected
    assert len(actual_rows) == len(expected) == 17
    assert path.read_bytes() == original_csv
    assert extract_payments(db.source) == payments  # ETL cannot modify the source.


def test_target_conflict_and_version_only_preserve_business_content(environment):
    settings, db = environment
    upload_id, _ = prepare(settings)
    execute(settings, db, upload_id)
    with db.sessions() as session:
        before = target_snapshot(session)
    with db.source.begin() as connection:
        connection.execute(text("UPDATE payments_source SET amount='99999' WHERE payment_id='PAY001'"))
    conflict = execute(settings, db, upload_id)
    assert conflict.stats["actions"] == {"conflict": 1, "unchanged": 102, "rejected": 2}
    assert conflict.stats["rejected"] == 18
    with db.sessions() as session:
        assert target_snapshot(session) == before
    with db.source.begin() as connection:
        connection.execute(text("UPDATE payments_source SET amount='10000', updated_at='2026-04-01T00:00:00Z' WHERE payment_id='PAY001'"))
    version = execute(settings, db, upload_id)
    assert version.stats["actions"] == {"version_only": 1, "unchanged": 102, "rejected": 2}
    with db.sessions() as session:
        after = target_snapshot(session)
    old_payment, new_payment = before["payments"][0], after["payments"][0]
    assert old_payment["amount"] == new_payment["amount"]
    assert new_payment["source_updated_at"] > old_payment["source_updated_at"]
    assert before["students"] == after["students"]


def test_source_connection_failure_preserves_existing_target(environment, tmp_path):
    settings, db = environment
    upload_id, _ = prepare(settings)
    execute(settings, db, upload_id)
    with db.sessions() as session:
        before = target_snapshot(session)
    original_source = db.source
    if original_source.dialect.name == "mysql":
        # mysql-test listens at 3306; no server is bound to 3307 inside its container.
        unavailable = create_engine(original_source.url.set(port=3307), connect_args={"connect_timeout": 1})
    else:
        unavailable = create_engine(f"sqlite:///{(tmp_path / 'missing-parent/source.db').as_posix()}")
    db.source = unavailable
    try:
        failed = execute(settings, db, upload_id)
        assert failed.status == "failed"
        assert failed.current_step == "extract"
        with db.sessions() as session:
            assert target_snapshot(session) == before
        root = settings.artifacts_dir / failed.run_id
        assert (root / "extract/students_raw.json").is_file()
        assert (root / "summary.json").is_file()
        assert not (root / "load/target_snapshot.json").exists()
    finally:
        unavailable.dispose()
        db.source = original_source
