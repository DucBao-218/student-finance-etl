"""Disposable real ETL server for browser acceptance; never uses .env/demo DBs.

Fault flags live only in this fixture's freshly created directory. No fault
controls or routes are installed in the production application.
"""
import argparse
import json
import re
import time
from pathlib import Path
from tempfile import mkdtemp

import uvicorn
from sqlalchemy import text

from app.config import PROJECT_ROOT, Settings
from app.db.session import Database
from app.etl import runner
from app.main import create_app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=18036)
    parser.add_argument("--state", type=Path, default=PROJECT_ROOT / "test-results/browser-fixture.json")
    args = parser.parse_args()
    base = PROJECT_ROOT / "test-results"
    base.mkdir(exist_ok=True)
    work = Path(mkdtemp(prefix="browser-fixture-", dir=base))
    settings = Settings(
        _env_file=None,
        source_database_url=f"sqlite:///{(work / 'source.db').as_posix()}",
        target_database_url=f"sqlite:///{(work / 'target.db').as_posix()}",
        storage_dir=work / "storage", artifacts_dir=work / "artifacts",
    )
    db = Database(settings)
    db.initialize()
    with db.source.begin() as connection:
        connection.execute(text("CREATE TABLE payments_source (payment_id VARCHAR(40) PRIMARY KEY, student_code VARCHAR(80), amount VARCHAR(80), payment_date VARCHAR(80), updated_at VARCHAR(80))"))
        seed = (PROJECT_ROOT / "sql/003_seed.sql").read_text(encoding="utf-8")
        for values in re.findall(r"\('([^']*)', '([^']*)', '([^']*)', '([^']*)', '([^']*)'\)", seed):
            connection.execute(text("INSERT INTO payments_source VALUES (:id, :code, :amount, :date, :version)"),
                               dict(zip(("id", "code", "amount", "date", "version"), values)))

    original_write, original_extract = runner.write_json, runner.extract_payments

    def write(root, name, value):
        if name == "load/actions.json" and (work / "fail-actions").exists():
            raise OSError("Browser fixture: export failure after commit")
        return original_write(root, name, value)

    def extract(engine):
        deadline = time.monotonic() + 30
        while (work / "hold-extract").exists():
            if time.monotonic() >= deadline:
                raise TimeoutError("Browser fixture hold exceeded 30 seconds")
            time.sleep(0.05)
        return original_extract(engine)

    runner.write_json, runner.extract_payments = write, extract
    args.state.parent.mkdir(parents=True, exist_ok=True)
    args.state.write_text(json.dumps({
        "url": f"http://127.0.0.1:{args.port}", "work": str(work),
        "source_db": str(work / "source.db"), "backend": "disposable SQLite; real app/API/ETL",
    }), encoding="utf-8")
    uvicorn.run(create_app(settings, db), host="127.0.0.1", port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
