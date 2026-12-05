"""Reproduce the Member 2 API/OpenAPI comparison on disposable SQLite databases."""
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from fastapi.testclient import TestClient

from app.config import PROJECT_ROOT, Settings
from app.db.session import Database
from app.etl.runner import create_run
from app.main import create_app
from app.api.schemas import ErrorResponse


def main():
    with TemporaryDirectory() as directory:
        root = Path(directory)
        settings = Settings(
            _env_file=None, storage_dir=root / "storage", artifacts_dir=root / "artifacts",
            source_database_url=f"sqlite:///{(root / 'source.db').as_posix()}",
            target_database_url=f"sqlite:///{(root / 'target.db').as_posix()}",
            max_upload_bytes=10000,
        )
        db = Database(settings)
        db.initialize()
        with TestClient(create_app(settings, db)) as client:
            spec = client.get("/openapi.json").json()["paths"]

            def check(label, method, route, expected, path=None, **kwargs):
                response = client.request(method, path or route, **kwargs)
                declared = spec[route][method.lower()]["responses"]
                print(f"{label}: {method} {route} -> {response.status_code}; OpenAPI {list(declared)}")
                assert response.status_code == expected
                assert str(expected) in declared, f"HTTP {expected} is missing from OpenAPI for {method} {route}"
                if expected >= 400:
                    ErrorResponse.model_validate(response.json())
                return response

            runs, uploads = "/api/runs", "/api/uploads/students"
            check("missing upload", "POST", runs, 404, json={"upload_id": str(uuid4())})
            check("invalid UUID", "POST", runs, 422, json={"upload_id": "x"})
            check("oversize", "POST", uploads, 413, files={"file": ("big.csv", b"x" * 10001)})
            check("missing columns", "POST", uploads, 422, files={"file": ("bad.csv", b"code\n1\n")})
            check("missing source table", "GET", "/api/sources/payments", 503)
            sample = PROJECT_ROOT / "data/samples/students.csv"
            upload = check("valid CSV", "POST", uploads, 201, files={"file": (sample.name, sample.read_bytes())})
            body = {"upload_id": upload.json()["upload_id"]}
            active = create_run(db, body["upload_id"])
            check("busy", "POST", runs, 409, json=body)
            route = "/api/runs/{run_id}/artifacts"
            path = f"/api/runs/{active}/artifacts"
            check("listing unavailable", "GET", route, 409, path)
            check("download unavailable", "GET", route + "/{name}", 409, path + "/summary.json")


if __name__ == "__main__":
    main()
