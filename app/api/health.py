from fastapi import APIRouter, Request
from sqlalchemy import inspect, select, text
from sqlalchemy.exc import SQLAlchemyError

from app.api.schemas import HealthResponse
from app.contracts import PAYMENT_COLUMNS
from app.db.models import Base, PipelineLock

router = APIRouter(tags=["System"])


@router.get("/health", response_model=HealthResponse)
def health(request: Request):
    databases, schemas = {}, {}
    for name in ("source", "target"):
        try:
            with getattr(request.app.state.db, name).connect() as connection:
                connection.execute(text("SELECT 1"))
                databases[name] = "connected"
                inspector = inspect(connection)
                if name == "source":
                    columns = {c["name"] for c in inspector.get_columns("payments_source")}
                    schemas[name] = "ready" if set(PAYMENT_COLUMNS) <= columns else "missing_columns"
                else:
                    tables = set(inspector.get_table_names())
                    if not set(Base.metadata.tables) <= tables or "alembic_version" not in tables:
                        schemas[name] = "needs_migration"
                    else:
                        lock = connection.execute(select(PipelineLock.lock_id).where(PipelineLock.lock_id == 1)).first()
                        schemas[name] = "ready" if lock else "needs_initialization"
        except SQLAlchemyError:
            databases.setdefault(name, "unavailable")
            schemas[name] = "unavailable"
    return {"databases": databases, "schema": schemas,
            "ready": all(value == "connected" for value in databases.values()) and all(value == "ready" for value in schemas.values())}
