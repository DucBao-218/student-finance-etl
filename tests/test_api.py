import json
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.api.schemas import ErrorResponse
from app.contracts import RunStatus, Step
from app.db.models import ETLRun, PipelineLock
from app.etl import runner
from app.etl.artifacts import REQUIRED_ARTIFACTS, write_json
from app.main import create_app
from scripts.member1_acceptance import Acceptance


def test_web_upload_run_history_and_download(environment):
    settings, db = environment
    with TestClient(create_app(settings, db)) as client:
        page = client.get("/")
        assert page.status_code == 200
        assert "Student Finance" in page.text
        assert client.get("/static/app.js").status_code == 200
        assert client.get("/api/health").json()["ready"] is True
        bad = client.post("/api/uploads/students", files={"file": ("bad.csv", b"code\n1\n", "text/csv")})
        assert bad.status_code == 422
        uploaded = client.post("/api/uploads/students", files={"file": ("students.csv", Path("data/samples/students.csv").read_bytes(), "text/csv")})
        assert uploaded.status_code == 201
        body = {"upload_id": uploaded.json()["upload_id"]}
        first = client.post("/api/runs", json=body)
        assert first.status_code == 202
        run_id = first.json()["run_id"]
        assert client.get(f"/api/runs/{run_id}").json()["status"] == "completed"
        assert len(client.get(f"/api/runs/{run_id}/rejections").json()) == 17
        assert len(client.get(f"/api/runs/{run_id}/actions").json()) == 105
        artifacts = client.get(f"/api/runs/{run_id}/artifacts").json()
        assert "load/target_snapshot.json" in artifacts
        assert client.get(f"/api/runs/{run_id}/artifacts/summary.json").status_code == 200
        assert client.get(f"/api/runs/{run_id}/artifacts/%2E%2E/%2E%2E/pyproject.toml").status_code == 404
        second = client.post("/api/runs", json=body).json()["run_id"]
        assert client.get(f"/api/runs/{second}").json()["stats"]["actions"]["unchanged"] == 103
        assert client.get("/api/overview").json()["total_amount"] == "16310000.00"
        assert len(client.get("/api/students?q=SV001").json()) == 1
        assert len(client.get("/api/payments?student_code=SV001").json()) == 2


def test_actions_export_error_preserves_committed_run(environment, monkeypatch):
    settings, db = environment
    failed_writes = []

    def fail_actions_export(root, relative, value):
        if relative == "load/actions.json":
            failed_writes.append((root, relative))
            raise OSError("Injected export failure: load/actions.json")
        write_json(root, relative, value)

    monkeypatch.setattr(runner, "write_json", fail_actions_export)
    with TestClient(create_app(settings, db)) as client:
        sample = Path("data/samples/students.csv")
        uploaded = client.post("/api/uploads/students", files={"file": (sample.name, sample.read_bytes())})
        assert uploaded.status_code == 201
        accepted = client.post("/api/runs", json={"upload_id": uploaded.json()["upload_id"]})
        assert accepted.status_code == 202
        run_id = accepted.json()["run_id"]
        run_url = f"/api/runs/{run_id}"
        root = settings.artifacts_dir / run_id
        assert failed_writes == [(root, "load/actions.json")]

        detail = client.get(run_url)
        assert detail.status_code == 200
        run = detail.json()
        assert run["status"] == run["current_step"] == "completed"
        assert run["finished_at"]
        assert "đã commit" in run["error"] and "xuất tệp" in run["error"]
        assert run["artifacts_ready"] is False

        overview = client.get("/api/overview").json()
        stats = run["stats"]
        assert overview["students"] == stats["target_students"] == 49
        assert overview["payments"] == stats["target_payments"] == 54
        assert overview["total_amount"] == "16310000.00"
        actions = client.get(f"{run_url}/actions").json()
        rejections = client.get(f"{run_url}/rejections").json()
        assert stats["actions"] == {"inserted": 103, "rejected": 2}
        assert len(actions) == 105
        assert len(rejections) == stats["rejected"] == 17
        with db.sessions() as session:
            assert session.get(PipelineLock, 1).active_run_id is None

        summary = json.loads((root / "summary.json").read_text(encoding="utf-8"))
        assert summary["run_id"] == run_id
        assert summary["status"] == "completed"
        assert summary["error"] == run["error"]
        assert client.get(f"{run_url}/artifacts").status_code == 409
        assert client.get(f"{run_url}/artifacts/summary.json").status_code == 409


def test_startup_interrupts_running_run_and_accepts_next(environment, record_property):
    settings, db = environment
    old_id = runner.create_run(db, str(uuid4()))
    runner.set_step(db, old_id, Step.TRANSFORM)
    with db.sessions() as session:
        old = session.get(ETLRun, old_id)
        assert (old.status, old.current_step) == ("running", "transform")
        assert session.get(PipelineLock, 1).active_run_id == old_id

    with TestClient(create_app(settings, db)) as client:
        old_url = f"/api/runs/{old_id}"
        recovered = client.get(old_url).json()
        assert (recovered["status"], recovered["current_step"]) == ("interrupted", "transform")
        assert recovered["finished_at"] and recovered["error"]
        assert recovered["artifacts_ready"] is False
        with db.sessions() as session:
            assert session.get(PipelineLock, 1).active_run_id is None
        sample = Path("data/samples/students.csv")
        upload = client.post("/api/uploads/students", files={"file": (sample.name, sample.read_bytes())})
        assert upload.status_code == 201
        accepted = client.post("/api/runs", json={"upload_id": upload.json()["upload_id"]})
        assert accepted.status_code == 202
        new_id = accepted.json()["run_id"]
        assert new_id != old_id
        assert client.get(f"/api/runs/{new_id}").json()["status"] == "completed"
        assert client.get(old_url).json() == recovered
        record_property("interrupted_run", old_id)
        record_property("replacement_run", new_id)


def test_artifact_endpoints_wait_until_export_is_ready(environment):
    settings, db = environment
    run_id = str(uuid4())
    with TestClient(create_app(settings, db)) as client:
        with db.sessions.begin() as session:
            session.add(ETLRun(
                run_id=run_id, upload_id=str(uuid4()),
                status=RunStatus.RUNNING, current_step=Step.LOAD,
            ))

        listing = client.get(f"/api/runs/{run_id}/artifacts")
        download = client.get(f"/api/runs/{run_id}/artifacts/summary.json")
        assert listing.status_code == 409
        assert download.status_code == 409
        assert "chưa sẵn sàng" in listing.json()["detail"]

        with db.sessions.begin() as session:
            run = session.get(ETLRun, run_id)
            run.status = RunStatus.COMPLETED
        assert client.get(f"/api/runs/{run_id}/artifacts").status_code == 409
        assert client.get(f"/api/runs/{run_id}/artifacts/summary.json").status_code == 409

        root = settings.artifacts_dir / run_id
        for name in REQUIRED_ARTIFACTS:
            write_json(root, name, {})

        ready = client.get(f"/api/runs/{run_id}/artifacts")
        assert ready.status_code == 200
        assert len(ready.json()) == len(REQUIRED_ARTIFACTS)
        assert client.get(f"/api/runs/{run_id}/artifacts/summary.json").status_code == 200


def test_member1_acceptance_collector_records_blocked_artifacts(environment, tmp_path):
    _, db = environment
    run_id = str(uuid4())
    with TestClient(create_app(*environment)) as client:
        with db.sessions.begin() as session:
            session.add(ETLRun(
                run_id=run_id, upload_id=str(uuid4()),
                status=RunStatus.FAILED, current_step=Step.EXTRACT,
            ))

        captured = Acceptance(client, {"target": db.target}, tmp_path, timeout=2).capture(run_id, successful=False)

    assert captured["artifact_listing_status"] == 409
    assert captured["artifact_download_status"] == 409
    assert captured["artifacts"] == {}
    assert captured["artifacts_unavailable"]


def test_upload_size_and_missing_file(environment):
    settings, db = environment
    settings.max_upload_bytes = 10
    with TestClient(create_app(settings, db)) as client:
        assert client.post("/api/uploads/students", files={"file": ("large.csv", b"x" * 11)}).status_code == 413
        assert client.post("/api/runs", json={"upload_id": "00000000-0000-0000-0000-000000000000"}).status_code == 404


def test_openapi_declares_actual_error_responses(environment):
    settings, db = environment
    with TestClient(create_app(settings, db)) as client:
        paths = client.get("/openapi.json").json()["paths"]

        def check(method, route, expected, path=None, **kwargs):
            response = client.request(method, path or route, **kwargs)
            assert response.status_code == expected
            declared = paths[route][method.lower()]["responses"]
            assert str(expected) in declared, (method, route, expected)
            ErrorResponse.model_validate(response.json())
            return response

        check("POST", "/api/runs", 404, json={"upload_id": str(uuid4())})
        check("POST", "/api/runs", 422, json={"upload_id": "invalid"})
        check("POST", "/api/uploads/students", 422)
        check("POST", "/api/uploads/students", 422, files={"file": ("bad.csv", b"code\n1\n")})
        settings.max_upload_bytes = 10
        check("POST", "/api/uploads/students", 413, files={"file": ("large.csv", b"x" * 11)})

        run_id = runner.create_run(db, str(uuid4()))
        route = "/api/runs/{run_id}"
        check("GET", route, 404, f"/api/runs/{uuid4()}")
        for suffix in ("/actions", "/rejections", "/artifacts", "/artifacts/{name}"):
            check("GET", route + suffix, 404,
                  f"/api/runs/{uuid4()}" + suffix.replace("{name}", "summary.json"))
        for suffix in ("/artifacts", "/artifacts/{name}"):
            check("GET", route + suffix, 409,
                  f"/api/runs/{run_id}" + suffix.replace("{name}", "summary.json"))

        settings.max_upload_bytes = 100000
        uploaded = client.post("/api/uploads/students", files={
            "file": ("students.csv", Path("data/samples/students.csv").read_bytes()),
        })
        assert uploaded.status_code == 201
        check("POST", "/api/runs", 409, json={"upload_id": uploaded.json()["upload_id"]})

        with db.source.begin() as connection:
            connection.execute(text("DROP TABLE payments_source"))
        check("GET", "/api/sources/payments", 503)
