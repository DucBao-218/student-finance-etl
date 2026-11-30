import logging
from collections import Counter
from uuid import uuid4

from sqlalchemy import select

from app.contracts import RunStatus, Source, Step
from app.db.models import ETLRun, Payment, PipelineLock, Rejection, Student, utcnow
from app.etl.artifacts import artifacts_complete, write_json
from app.etl.extract import extract_payments, extract_students
from app.etl.load import load
from app.etl.transform import transform

logger = logging.getLogger(__name__)


class PipelineBusy(Exception):
    pass


def create_run(db, upload_id: str) -> str:
    run_id = str(uuid4())
    with db.sessions.begin() as session:
        lock = session.execute(select(PipelineLock).where(PipelineLock.lock_id == 1).with_for_update()).scalar_one()
        if lock.active_run_id:
            raise PipelineBusy("Đang có một lượt ETL hoạt động.")
        session.add(ETLRun(run_id=run_id, upload_id=upload_id))
        lock.active_run_id = run_id
    return run_id


def recover_interrupted(db, settings=None):
    """Call only on startup of the single application process."""
    with db.sessions.begin() as session:
        lock = session.get(PipelineLock, 1)
        if settings and lock and lock.active_run_id:
            active = session.get(ETLRun, lock.active_run_id)
            if active and active.status == RunStatus.COMPLETED and not artifacts_complete(settings.artifacts_dir / active.run_id):
                active.error = "Dữ liệu đã commit nhưng xuất minh chứng bị gián đoạn khi ứng dụng dừng. Xem nhật ký database."
        for run in session.scalars(select(ETLRun).where(ETLRun.status.in_([RunStatus.QUEUED, RunStatus.RUNNING]))):
            run.status = RunStatus.INTERRUPTED
            run.finished_at = utcnow()
            run.error = "Ứng dụng đã dừng trước khi lượt chạy hoàn tất. Hãy tạo lượt chạy mới."
        if lock:
            lock.active_run_id = None


def set_step(db, run_id, step):
    with db.sessions.begin() as session:
        run = session.get(ETLRun, run_id)
        run.status, run.current_step = RunStatus.RUNNING, step


def target_snapshot(session):
    return {
        "students": [dict(student_code=s.student_code, full_name=s.full_name, birth_date=s.birth_date,
                          email=s.email, source_updated_at=s.source_updated_at)
                     for s in session.scalars(select(Student).order_by(Student.student_code))],
        "payments": [dict(payment_id=p.payment_id, student_code=p.student_code, amount=p.amount,
                          payment_date=p.payment_date, source_updated_at=p.source_updated_at)
                     for p in session.scalars(select(Payment).order_by(Payment.payment_id))],
    }


def run_pipeline(db, settings, run_id: str):
    root = settings.artifacts_dir / run_id
    committed = False
    try:
        with db.sessions() as session:
            upload_id = session.get(ETLRun, run_id).upload_id
        set_step(db, run_id, Step.EXTRACT)
        students_raw = extract_students(settings.storage_dir / "uploads" / f"{upload_id}.csv")
        write_json(root, "extract/students_raw.json", students_raw)
        payments_raw = extract_payments(db.source)
        write_json(root, "extract/payments_raw.json", payments_raw)

        set_step(db, run_id, Step.TRANSFORM)
        students, rejected_students = transform(students_raw, Source.STUDENTS)
        payments, rejected_payments = transform(payments_raw, Source.PAYMENTS)
        rejected = rejected_students + rejected_payments
        write_json(root, "transform/students_clean.json", students)
        write_json(root, "transform/payments_clean.json", payments)
        write_json(root, "transform/rejected.json", rejected)
        with db.sessions.begin() as session:
            session.add_all(Rejection(run_id=run_id, **item) for item in rejected)

        set_step(db, run_id, Step.LOAD)
        with db.sessions.begin() as session:
            actions, load_rejected = load(session, run_id, students, payments)
            session.add_all(Rejection(run_id=run_id, **item) for item in load_rejected)
            rejected += load_rejected
            snapshot = target_snapshot(session)
            stats = {
                "input_students": len(students_raw), "input_payments": len(payments_raw),
                "clean_students": len(students), "clean_payments": len(payments),
                "rejected": len(rejected),
                "actions": dict(Counter(item["action"] for item in actions)),
                "target_students": len(snapshot["students"]), "target_payments": len(snapshot["payments"]),
            }
            run = session.get(ETLRun, run_id)
            run.status, run.current_step = RunStatus.COMPLETED, Step.COMPLETED
            run.finished_at, run.stats = utcnow(), stats
            # Business changes, committed actions and completed status share one transaction.
        committed = True
        write_json(root, "transform/rejected.json", rejected)
        write_json(root, "load/actions.json", actions)
        write_json(root, "load/target_snapshot.json", snapshot)
        write_json(root, "summary.json", {"run_id": run_id, "status": RunStatus.COMPLETED,
                                         "started_at": run.started_at.isoformat() + "Z",
                                         "finished_at": run.finished_at.isoformat() + "Z", "stats": stats})
    except Exception as exc:
        logger.exception("ETL run %s failed", run_id)
        message = ("Dữ liệu đã commit, nhưng xuất tệp minh chứng thất bại. Xem nhật ký trong database."
                   if committed else f"ETL thất bại ({type(exc).__name__}). Xem nhật ký máy chủ.")
        if isinstance(exc, (ValueError, UnicodeError)) and not committed:
            message = str(exc)
        try:
            with db.sessions.begin() as session:
                run = session.get(ETLRun, run_id)
                run.error = message
                if not committed:
                    run.status, run.finished_at = RunStatus.FAILED, utcnow()
        except Exception:
            logger.exception("Could not persist failure status for %s", run_id)
        try:
            write_json(root, "summary.json", {"run_id": run_id,
                                             "status": RunStatus.COMPLETED if committed else RunStatus.FAILED,
                                             "error": message})
        except OSError:
            logger.exception("Could not write failure artifact for %s", run_id)
    finally:
        try:
            with db.sessions.begin() as session:
                lock = session.get(PipelineLock, 1)
                if lock and lock.active_run_id == run_id:
                    lock.active_run_id = None
        except Exception:
            logger.exception("Could not release pipeline lock for %s; restart after restoring DB", run_id)
