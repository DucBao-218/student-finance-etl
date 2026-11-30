from copy import deepcopy

import pytest

from app.etl.extract import parse_students
from app.etl.transform import DataError, normalize_payment, normalize_student, parse_date, transform


def student(**changes):
    return {"student_code": " sv001 ", "full_name": " Nguyễn  Văn A ", "birth_date": "02/03/2004",
            "email": " A@EXAMPLE.TEST ", "updated_at": "2026-01-01T07:00:00+07:00", **changes}


def test_normalization_preserves_name_and_parses_explicit_dates():
    result = normalize_student(student())
    assert result["student_code"] == "SV001"
    assert result["full_name"] == "Nguyễn Văn A"
    assert result["email"] == "a@example.test"
    assert str(result["birth_date"]) == "2004-03-02"
    assert result["source_updated_at"].hour == 0
    with pytest.raises(DataError):
        parse_date("31/02/2026")


def test_conflict_quarantines_key_without_mutating_source():
    records = [{"source_row": str(i), "data": value} for i, value in enumerate([
        student(), student(full_name="Tên khác"), student(updated_at="2025-01-01T00:00:00Z")])]
    before = deepcopy(records)
    clean, rejected = transform(records, "students")
    assert clean == []
    assert len(rejected) == 3
    assert {r["error_code"] for r in rejected} == {"SOURCE_CONFLICT"}
    assert records == before


@pytest.mark.parametrize("amount", ["0", "-1", "NaN", "Infinity", "1.001", "10000000000000", "abc"])
def test_invalid_money(amount):
    with pytest.raises(DataError, match="Số tiền"):
        normalize_payment(dict(payment_id="PAY001", student_code="SV001", amount=amount,
                               payment_date="2026-01-01", updated_at="2026-01-01T00:00:00Z"))


def test_csv_structure_errors():
    with pytest.raises(ValueError, match="thiếu cột"):
        parse_students(b"student_code,full_name\nSV001,A\n")
    with pytest.raises(ValueError, match="số lượng"):
        parse_students(b"student_code,full_name,birth_date,email,updated_at\nSV001,A\n")
