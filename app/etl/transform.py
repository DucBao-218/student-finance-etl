import re
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from app.contracts import CleanRecord, RawRecord, RejectedRecord, Source

class DataError(ValueError):
    def __init__(self, code: str, reason: str):
        self.code = code
        super().__init__(reason)


def student_code(value: str) -> str:
    code = (value or "").strip().upper()
    if not re.fullmatch(r"SV\d{3,8}", code):
        raise DataError("INVALID_STUDENT_CODE", "Mã phải có dạng SV và 3–8 chữ số.")
    return code


def parse_date(value: str):
    for pattern in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime((value or "").strip(), pattern).date()
        except ValueError:
            continue
    raise DataError("INVALID_DATE", "Ngày sai; hỗ trợ DD/MM/YYYY và YYYY-MM-DD.")


def parse_updated_at(value: str):
    try:
        parsed = datetime.fromisoformat((value or "").strip().replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            raise ValueError("Timezone required")
        return parsed.astimezone(timezone.utc).replace(tzinfo=None)
    except ValueError as exc:
        raise DataError("INVALID_VERSION", "updated_at phải là ISO 8601 có múi giờ.") from exc


def normalize_student(raw: dict) -> dict:
    name = " ".join((raw["full_name"] or "").split())
    email = (raw["email"] or "").strip().lower()
    if not name or len(name) > 200:
        raise DataError("INVALID_NAME", "Họ tên bắt buộc, tối đa 200 ký tự.")
    if len(email) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise DataError("INVALID_EMAIL", "Email không hợp lệ.")
    return dict(student_code=student_code(raw["student_code"]), full_name=name,
                birth_date=parse_date(raw["birth_date"]), email=email,
                source_updated_at=parse_updated_at(raw["updated_at"]))


def normalize_payment(raw: dict) -> dict:
    key = (raw["payment_id"] or "").strip()
    if not re.fullmatch(r"[A-Z0-9_-]{1,40}", key):
        raise DataError("INVALID_PAYMENT_ID", "Mã giao dịch phải gồm chữ hoa, số, _ hoặc -.")
    try:
        amount = Decimal(str(raw["amount"]).strip())
        if not amount.is_finite() or amount <= 0 or amount >= Decimal("10000000000000"):
            raise InvalidOperation
        if amount != amount.quantize(Decimal("0.01")):
            raise InvalidOperation
    except (InvalidOperation, ValueError) as exc:
        raise DataError("INVALID_AMOUNT", "Số tiền phải dương, tối đa 2 chữ số thập phân và vừa DECIMAL(15,2).") from exc
    return dict(payment_id=key, student_code=student_code(raw["student_code"]),
                amount=amount, payment_date=parse_date(raw["payment_date"]),
                source_updated_at=parse_updated_at(raw["updated_at"]))


def rejection(source: str, record: RawRecord, code: str, reason: str) -> RejectedRecord:
    return dict(source=source, source_row=record["source_row"], raw_data=record["data"],
                error_code=code, reason=reason)


def transform(records: list[RawRecord], source: str) -> tuple[list[CleanRecord], list[RejectedRecord]]:
    """Validate first, then deduplicate by normalized key and latest source version."""
    source = Source(source)
    normalizer = normalize_student if source == Source.STUDENTS else normalize_payment
    key_name = "student_code" if source == Source.STUDENTS else "payment_id"
    groups, rejected, clean = {}, [], []
    for record in records:
        try:
            data = normalizer(record["data"])
            groups.setdefault(data[key_name], []).append((data, record))
        except DataError as exc:
            rejected.append(rejection(source, record, exc.code, str(exc)))
    for entries in groups.values():
        newest = max(data["source_updated_at"] for data, _ in entries)
        latest = [(data, record) for data, record in entries if data["source_updated_at"] == newest]
        winner = latest[0][0]
        if any(data != winner for data, _ in latest):
            rejected.extend(rejection(source, record, "SOURCE_CONFLICT", "Cùng khóa, phiên bản mới nhất có nội dung khác nhau.")
                            for _, record in entries)
            continue
        clean.append({"source_row": latest[0][1]["source_row"], "raw_data": latest[0][1]["data"], "data": winner})
        kept = False
        for data, record in entries:
            if data == winner and not kept:
                kept = True
                continue
            code = "DUPLICATE" if data == winner else "SUPERSEDED"
            rejected.append(rejection(source, record, code, "Bỏ dòng trùng hoặc phiên bản cũ hơn trong nguồn."))
    return clean, rejected
