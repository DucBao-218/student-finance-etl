from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import FileResponse
from sqlalchemy import func, select

from app.api.common import find_run, serialize_run
from app.api.schemas import ErrorResponse, PaymentResponse, StudentResponse
from app.db.models import ETLRun, LoadResult, Payment, Rejection, Student

router = APIRouter(tags=["Results"])


@router.get("/overview")
def overview(request: Request):
    with request.app.state.db.sessions() as session:
        latest = session.scalar(select(ETLRun).order_by(ETLRun.started_at.desc()).limit(1))
        return {
            "students": session.scalar(select(func.count()).select_from(Student)),
            "payments": session.scalar(select(func.count()).select_from(Payment)),
            "total_amount": str(session.scalar(select(func.sum(Payment.amount))) or Decimal("0")),
            "latest_run": serialize_run(latest, request.app.state.settings) if latest else None,
        }


@router.get("/runs/{run_id}/rejections", responses={
    404: {"model": ErrorResponse, "description": "Không tìm thấy lượt chạy."},
})
def rejections(run_id: UUID, request: Request):
    with request.app.state.db.sessions() as session:
        find_run(session, run_id)
        return [dict(source=r.source, source_row=r.source_row, raw_data=r.raw_data,
                     error_code=r.error_code, reason=r.reason)
                for r in session.scalars(select(Rejection).where(Rejection.run_id == str(run_id)).order_by(Rejection.id))]


@router.get("/runs/{run_id}/actions", responses={
    404: {"model": ErrorResponse, "description": "Không tìm thấy lượt chạy."},
})
def actions(run_id: UUID, request: Request):
    with request.app.state.db.sessions() as session:
        find_run(session, run_id)
        return [dict(entity=r.entity, business_key=r.business_key, action=r.action)
                for r in session.scalars(select(LoadResult).where(LoadResult.run_id == str(run_id)).order_by(LoadResult.id))]


@router.get("/runs/{run_id}/artifacts", responses={
    404: {"model": ErrorResponse, "description": "Không tìm thấy lượt chạy."},
    409: {"model": ErrorResponse, "description": "Tệp kết quả chưa sẵn sàng."},
})
def list_artifacts(run_id: UUID, request: Request):
    with request.app.state.db.sessions() as session:
        run = find_run(session, run_id)
        if not serialize_run(run, request.app.state.settings)["artifacts_ready"]:
            raise HTTPException(409, "Tệp kết quả chưa sẵn sàng cho lượt chạy này.")
    root = request.app.state.settings.artifacts_dir / str(run_id)
    return [p.relative_to(root).as_posix() for p in sorted(root.rglob("*.json"))]


@router.get("/runs/{run_id}/artifacts/{name:path}", responses={
    404: {"model": ErrorResponse, "description": "Không tìm thấy lượt chạy hoặc tệp JSON."},
    409: {"model": ErrorResponse, "description": "Tệp kết quả chưa sẵn sàng."},
})
def download_artifact(run_id: UUID, name: str, request: Request):
    with request.app.state.db.sessions() as session:
        run = find_run(session, run_id)
        if not serialize_run(run, request.app.state.settings)["artifacts_ready"]:
            raise HTTPException(409, "Tệp kết quả chưa sẵn sàng cho lượt chạy này.")
    root = (request.app.state.settings.artifacts_dir / str(run_id)).resolve()
    path = (root / name).resolve()
    if not path.is_relative_to(root) or path.suffix != ".json" or not path.is_file():
        raise HTTPException(404, "Không tìm thấy tệp kết quả.")
    return FileResponse(path, media_type="application/json", filename=path.name)


@router.get("/students", response_model=list[StudentResponse])
def students(request: Request, q: str = "", limit: int = Query(100, ge=1, le=500)):
    with request.app.state.db.sessions() as session:
        statement = select(Student).order_by(Student.student_code).limit(limit)
        if q:
            statement = statement.where(Student.student_code.contains(q.strip().upper(), autoescape=True))
        return [dict(student_code=s.student_code, full_name=s.full_name, birth_date=s.birth_date, email=s.email)
                for s in session.scalars(statement)]


@router.get("/payments", response_model=list[PaymentResponse])
def payments(request: Request, student_code: str | None = None, limit: int = Query(100, ge=1, le=500)):
    with request.app.state.db.sessions() as session:
        statement = select(Payment).order_by(Payment.payment_id).limit(limit)
        if student_code:
            statement = statement.where(Payment.student_code == student_code.strip().upper())
        return [dict(payment_id=p.payment_id, student_code=p.student_code,
                     amount=str(p.amount), payment_date=p.payment_date) for p in session.scalars(statement)]
