from fastapi import HTTPException

from app.contracts import RunStatus
from app.db.models import ETLRun
from app.etl.artifacts import artifacts_complete


def serialize_run(run, settings):
    root = settings.artifacts_dir / run.run_id
    ready = run.status == RunStatus.COMPLETED and not run.error and artifacts_complete(root)
    return dict(run_id=run.run_id, upload_id=run.upload_id, status=run.status,
                current_step=run.current_step, started_at=run.started_at.isoformat() + "Z",
                finished_at=run.finished_at.isoformat() + "Z" if run.finished_at else None,
                stats=run.stats, error=run.error, artifacts_ready=ready)


def find_run(session, run_id):
    run = session.get(ETLRun, str(run_id))
    if run is None:
        raise HTTPException(404, "Không tìm thấy lượt chạy.")
    return run
