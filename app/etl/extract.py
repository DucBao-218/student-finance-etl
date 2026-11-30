import csv
import io
from pathlib import Path

from sqlalchemy import text

from app.contracts import RawRecord, STUDENT_COLUMNS


def parse_students(content: bytes) -> list[RawRecord]:
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig"), newline=""), strict=True)
    headers = reader.fieldnames or []
    missing = set(STUDENT_COLUMNS) - set(headers)
    if missing:
        raise ValueError("CSV thiếu cột: " + ", ".join(sorted(missing)))
    if len(headers) != len(set(headers)):
        raise ValueError("CSV có tên cột trùng nhau.")
    records = []
    for index, row in enumerate(reader, start=2):
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"CSV sai số lượng ô tại bản ghi {index}.")
        records.append({"source_row": str(index), "data": row})
    if not records:
        raise ValueError("CSV không có bản ghi.")
    return records


def extract_students(path: Path) -> list[RawRecord]:
    return parse_students(path.read_bytes())


def extract_payments(engine) -> list[RawRecord]:
    with engine.connect() as connection:
        rows = connection.execute(text(
            "SELECT payment_id, student_code, amount, payment_date, updated_at "
            "FROM payments_source ORDER BY payment_id"
        )).mappings()
        return [{"source_row": str(row["payment_id"]), "data": dict(row)} for row in rows]
