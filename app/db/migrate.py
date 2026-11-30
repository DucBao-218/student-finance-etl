"""Upgrade new targets or adopt a structurally matching legacy target, preserving rows."""
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext

from app.config import PROJECT_ROOT


def upgrade_schema(engine):
    config = Config(str(PROJECT_ROOT / "alembic.ini"))
    with engine.begin() as connection:
        from sqlalchemy import inspect

        tables = set(inspect(connection).get_table_names())
        config.attributes["connection"] = connection
        legacy = tables - {"alembic_version"}
        if legacy and "alembic_version" not in tables:
            # Compare against revision 0001 itself, not mutable current ORM metadata.
            from sqlalchemy import MetaData, create_engine
            baseline = create_engine("sqlite://")
            try:
                baseline_config = Config(str(PROJECT_ROOT / "alembic.ini"))
                with baseline.begin() as baseline_connection:
                    baseline_config.attributes["connection"] = baseline_connection
                    command.upgrade(baseline_config, "0001")
                    metadata = MetaData()
                    metadata.reflect(baseline_connection)
                    metadata.remove(metadata.tables["alembic_version"])
                context = MigrationContext.configure(connection, opts={"compare_type": True})
                differences = compare_metadata(context, metadata)
                if differences:
                    raise RuntimeError("Schema cũ khác revision 0001; dừng để bảo toàn dữ liệu. Kiểm tra schema/migration trước khi chạy lại.")
            finally:
                baseline.dispose()
            command.stamp(config, "0001")
        command.upgrade(config, "head")
