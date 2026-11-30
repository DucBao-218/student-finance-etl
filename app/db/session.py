from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.config import Settings
from app.db.models import PipelineLock


class Database:
    def __init__(self, settings: Settings):
        def engine(url):
            options = {"pool_pre_ping": True}
            if make_url(url).get_backend_name() == "mysql":
                options["connect_args"] = {"connect_timeout": settings.db_connect_timeout}
                options["pool_timeout"] = settings.db_connect_timeout
            return create_engine(url, **options)

        self.source = engine(settings.source_database_url)
        self.target = engine(settings.target_database_url)
        self.sessions = sessionmaker(self.target, expire_on_commit=False)

    def initialize(self):
        from app.db.migrate import upgrade_schema

        upgrade_schema(self.target)
        with self.sessions.begin() as session:
            if session.get(PipelineLock, 1) is None:
                session.add(PipelineLock(lock_id=1))

    def dispose(self):
        self.source.dispose()
        self.target.dispose()
