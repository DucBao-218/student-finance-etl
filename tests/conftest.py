import os
import re
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import make_url

from app.config import Settings
from app.db.session import Database


BACKENDS = ["sqlite"] + (["mysql"] if os.environ.get("MYSQL_TEST_ADMIN_URL") else [])


@pytest.fixture(params=BACKENDS)
def environment(tmp_path, request):
    """MySQL tests use randomly named databases in the isolated test service only."""
    admin, names = None, []
    if request.param == "mysql":
        admin_url = make_url(os.environ["MYSQL_TEST_ADMIN_URL"])
        # Deliberately refuse the local demo server; use compose.test.yaml.
        if admin_url.host != "mysql-test":
            pytest.fail("MYSQL_TEST_ADMIN_URL chỉ được trỏ tới service mysql-test biệt lập.")
        admin = create_engine(admin_url)
        names = [f"etl_test_{uuid4().hex}_{suffix}" for suffix in ("source", "target")]
        with admin.begin() as connection:
            for name in names:
                connection.execute(text(f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4"))
        source_url, target_url = [admin_url.set(database=name) for name in names]
        source_url, target_url = str(source_url.render_as_string(hide_password=False)), str(target_url.render_as_string(hide_password=False))
    else:
        source_url = f"sqlite:///{(tmp_path / 'source.db').as_posix()}"
        target_url = f"sqlite:///{(tmp_path / 'target.db').as_posix()}"
    settings = Settings(_env_file=None,
                        source_database_url=source_url,
                        target_database_url=target_url,
                        storage_dir=tmp_path / "storage", artifacts_dir=tmp_path / "artifacts")
    db = Database(settings)

    if request.param == "sqlite":
        @event.listens_for(db.target, "connect")
        def foreign_keys(connection, _):
            connection.execute("PRAGMA foreign_keys=ON")

    try:
        db.initialize()
        with db.source.begin() as connection:
            connection.execute(text("CREATE TABLE payments_source (payment_id VARCHAR(40) PRIMARY KEY, student_code VARCHAR(80), amount VARCHAR(80), payment_date VARCHAR(80), updated_at VARCHAR(80))"))
            from pathlib import Path
            sql = Path("sql/003_seed.sql").read_text(encoding="utf-8")
            for values in re.findall(r"\('([^']*)', '([^']*)', '([^']*)', '([^']*)', '([^']*)'\)", sql):
                connection.execute(text("INSERT INTO payments_source VALUES (:id, :code, :amount, :date, :version)"),
                                   dict(zip(["id", "code", "amount", "date", "version"], values)))
        yield settings, db
    finally:
        db.dispose()
        if admin:
            with admin.begin() as connection:
                for name in names:
                    connection.execute(text(f"DROP DATABASE `{name}`"))
            admin.dispose()
