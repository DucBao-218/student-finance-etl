import json
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import func, select, text

from app.db.models import ETLRun, LoadResult, Payment, PipelineLock, Rejection, Student
from app.etl.runner import PipelineBusy, create_run, recover_interrupted, run_pipeline, target_snapshot


def upload(settings):
    upload_id = str(uuid4())
    directory = settings.storage_dir / "uploads"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{upload_id}.csv").write_bytes(Path("data/samples/students.csv").read_bytes())
    return upload_id


def run(settings, db, upload_id):
    run_id = create_run(db, upload_id)
    run_pipeline(db, settings, run_id)
    with db.sessions() as session:
        return run_id, session.get(ETLRun, run_id)


def test_baseline_and_rerun_use_independent_expected_results(environment):
    settings, db = environment
    expected = json.loads(Path("data/expected/baseline.json").read_text())
    upload_id = upload(settings)
    first_id, first = run(settings, db, upload_id)
    assert first.status == "completed", first.error
    for field in ("input_students", "input_payments", "clean_students", "clean_payments", "rejected", "target_students", "target_payments"):
        assert first.stats[field] == expected[field]
    assert first.stats["actions"] == expected["first_run_actions"]
    with db.sessions() as session:
        before = target_snapshot(session)
        assert str(session.scalar(select(func.sum(Payment.amount)))) == expected["total_amount"]
        assert session.get(Student, "SV004").email == "new004@example.test"
        assert session.get(Student, "SV049") is None
        for key in expected["excluded_payment_ids"]:
            assert session.get(Payment, key) is None
    second_id, second = run(settings, db, upload_id)
    assert second.status == "completed", second.error
    assert second.stats["actions"] == expected["second_run_actions"]
    with db.sessions() as session:
        assert target_snapshot(session) == before
        assert session.scalar(select(func.count()).select_from(Rejection)) == 34
    for run_id in (first_id, second_id):
        root = settings.artifacts_dir / run_id
        assert (root / "extract/payments_raw.json").is_file()
        assert len(json.loads((root / "transform/rejected.json").read_text(encoding="utf-8"))) == 17
        assert json.loads((root / "summary.json").read_text())["status"] == "completed"


def test_load_failure_rolls_back_business_data_and_keeps_history(environment, monkeypatch):
    settings, db = environment
    from app.etl import runner
    real_load = runner.load

    def fail_after_load(*args):
        real_load(*args)
        raise RuntimeError("Injected failure before commit")

    monkeypatch.setattr(runner, "load", fail_after_load)
    run_id, result = run(settings, db, upload(settings))
    assert result.status == "failed"
    assert result.current_step == "load"
    with db.sessions() as session:
        assert session.scalar(select(func.count()).select_from(Student)) == 0
        assert session.scalar(select(func.count()).select_from(Payment)) == 0
        assert session.scalar(select(func.count()).select_from(LoadResult)) == 0
        assert session.scalar(select(func.count()).select_from(Rejection)) == 15
        assert session.get(PipelineLock, 1).active_run_id is None
    assert (settings.artifacts_dir / run_id / "summary.json").is_file()


def test_lock_and_restart_recovery(environment):
    settings, db = environment
    run_id = create_run(db, upload(settings))
    with pytest.raises(PipelineBusy):
        create_run(db, "another-upload")
    recover_interrupted(db)
    with db.sessions() as session:
        assert session.get(ETLRun, run_id).status == "interrupted"
        assert session.get(PipelineLock, 1).active_run_id is None


def test_newer_source_updates_and_older_source_cannot_overwrite(environment):
    settings, db = environment
    upload_id = upload(settings)
    run(settings, db, upload_id)
    with db.source.begin() as connection:
        connection.execute(text("UPDATE payments_source SET amount='123.45', updated_at='2026-04-01T00:00:00Z' WHERE payment_id='PAY001'"))
    _, updated = run(settings, db, upload_id)
    assert updated.stats["actions"]["updated"] == 1
    with db.source.begin() as connection:
        connection.execute(text("UPDATE payments_source SET amount='999', updated_at='2026-02-01T00:00:00Z' WHERE payment_id='PAY001'"))
    _, stale = run(settings, db, upload_id)
    assert stale.stats["actions"]["stale"] == 1
    with db.sessions() as session:
        assert str(session.get(Payment, "PAY001").amount) == "123.45"
