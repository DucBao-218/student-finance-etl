import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes import router
from app.config import Settings
from app.db.session import Database
from app.etl.runner import recover_interrupted

logger = logging.getLogger(__name__)
APP_DIR = Path(__file__).parent


def create_app(settings: Settings | None = None, database: Database | None = None):
    settings = settings or Settings()
    db = database or Database(settings)
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    @asynccontextmanager
    async def lifespan(application):
        settings.storage_dir.mkdir(parents=True, exist_ok=True)
        settings.artifacts_dir.mkdir(parents=True, exist_ok=True)
        try:
            recover_interrupted(db, settings)
        except SQLAlchemyError:
            logger.warning("Target DB not ready. Run python -m scripts.init_db after starting MySQL.")
        try:
            yield
        finally:
            db.dispose()

    application = FastAPI(title="Student Finance ETL", version="0.1.0", lifespan=lifespan)
    application.state.settings, application.state.db = settings, db
    application.include_router(router)
    application.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")
    templates = Jinja2Templates(directory=APP_DIR / "templates")

    @application.exception_handler(SQLAlchemyError)
    async def database_error(request: Request, exc: SQLAlchemyError):
        logger.error("Database request failed: %s", type(exc).__name__)
        return JSONResponse(status_code=503, content={"detail": "Database chưa sẵn sàng. Kiểm tra MySQL và khởi tạo schema theo README."})

    @application.get("/", include_in_schema=False)
    def home(request: Request):
        return templates.TemplateResponse(request=request, name="index.html", context={})

    return application


app = create_app()
