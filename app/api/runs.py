from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, Request
from sqlalchemy import select

from app.api.common import find_run, serialize_run
from app.api.schemas import ErrorResponse, RunAccepted, RunRequest, RunResponse
from app.contracts import RunStatus
from app.db.models import ETLRun
from app.etl.runner import PipelineBusy, create_run, run_pipeline

router = APIRouter(tags=["Runs"])


@router.post("/runs", status_code=202, response_model=RunAccepted, responses={
    404: {"model": ErrorResponse, "description": "Không tìm thấy CSV đã tải lên."},
    409: {"model": ErrorResponse, "description": "Một lượt ETL khác đang hoạt động."},
})
def start_run(body: RunRequest, request: Request, background: BackgroundTasks):
    upload_id = str(body.upload_id)
    settings, db = request.app.state.settings, request.app.state.db
    if not (settings.storage_dir / "uploads" / f"{upload_id}.csv").is_file():
        raise HTTPException(404, "Không tìm thấy CSV đã tải lên.")
    try:
        run_id = create_run(db, upload_id)
    except PipelineBusy as exc:
        raise HTTPException(409, str(exc)) from exc
    background.add_task(run_pipeline, db, settings, run_id)
    return {"run_id": run_id, "status": RunStatus.QUEUED}


@router.get("/runs", response_model=list[RunResponse])
def list_runs(request: Request, limit: int = Query(30, ge=1, le=100)):
    with request.app.state.db.sessions() as session:
        return [serialize_run(run, request.app.state.settings) for run in session.scalars(select(ETLRun).order_by(ETLRun.started_at.desc()).limit(limit))]


@router.get("/runs/{run_id}", response_model=RunResponse, responses={
    404: {"model": ErrorResponse, "description": "Không tìm thấy lượt chạy."},
})
def get_run(run_id: UUID, request: Request):
    with request.app.state.db.sessions() as session:
        return serialize_run(find_run(session, run_id), request.app.state.settings)
