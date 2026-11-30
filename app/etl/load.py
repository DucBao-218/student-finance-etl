from app.contracts import Action, CleanRecord, LoadAction, RejectedRecord, Source
from app.db.models import LoadResult, Payment, Student
from app.etl.transform import rejection


def load(session, run_id: str, students: list[CleanRecord], payments: list[CleanRecord]) -> tuple[list[LoadAction], list[RejectedRecord]]:
    """Caller owns the transaction. No truncate/delete and no implicit commit."""
    actions, rejected = [], []
    for entity, model, key_name, records in (
        (Source.STUDENTS, Student, "student_code", students),
        (Source.PAYMENTS, Payment, "payment_id", payments),
    ):
        for record in records:
            data = record["data"]
            key = data[key_name]
            raw = {"source_row": record["source_row"], "data": record["raw_data"]}
            if entity == Source.PAYMENTS and session.get(Student, data["student_code"]) is None:
                rejected.append(rejection(entity, raw, "UNKNOWN_STUDENT", "Không tìm thấy sinh viên hợp lệ ở đích."))
                action = Action.REJECTED
            else:
                existing = session.get(model, key)
                if existing is None:
                    session.add(model(**data))
                    action = Action.INSERTED
                else:
                    version = data["source_updated_at"]
                    same = all(getattr(existing, field) == value for field, value in data.items() if field != "source_updated_at")
                    if version < existing.source_updated_at:
                        action = Action.STALE
                    elif version == existing.source_updated_at:
                        action = Action.UNCHANGED if same else Action.CONFLICT
                        if not same:
                            rejected.append(rejection(entity, raw, "TARGET_CONFLICT", "Cùng phiên bản nhưng nội dung khác đích."))
                    else:
                        for field, value in data.items():
                            setattr(existing, field, value)
                        action = Action.VERSION_ONLY if same else Action.UPDATED
            item = dict(entity=entity, business_key=key, action=action)
            actions.append(item)
            session.add(LoadResult(run_id=run_id, **item))
        session.flush()  # Students must exist before payment foreign keys are checked.
    return actions, rejected
