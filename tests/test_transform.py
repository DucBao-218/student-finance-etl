from copy import deepcopy
from datetime import date, datetime
from pathlib import Path

import pytest

from app.etl.extract import extract_students, parse_students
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
    assert result["source_updated_at"] == datetime(2026, 1, 1)


def test_day_first_date_and_invalid_calendar_date():
    assert parse_date("03/04/2026") == date(2026, 4, 3)
    with pytest.raises(DataError) as error:
        parse_date("31/02/2026")
    assert error.value.code == "INVALID_DATE"


def test_normalized_duplicate_keeps_first_input_and_its_lineage():
    sample = Path(__file__).resolve().parents[1] / "data" / "samples" / "students.csv"
    first, duplicate = [
        record for record in extract_students(sample) if record["source_row"] in {"3", "53"}
    ]
    before = deepcopy([first, duplicate])
    assert first["data"] != duplicate["data"]

    clean, rejected = transform([first, duplicate], "students")
    reversed_clean, reversed_rejected = transform([duplicate, first], "students")

    assert len(clean) == len(reversed_clean) == 1
    assert (clean[0]["source_row"], clean[0]["raw_data"]) == ("3", before[0]["data"])
    assert (reversed_clean[0]["source_row"], reversed_clean[0]["raw_data"]) == ("53", before[1]["data"])
    assert [(row["source_row"], row["error_code"], row["raw_data"]) for row in rejected] == [
        ("53", "DUPLICATE", before[1]["data"]),
    ]
    assert [(row["source_row"], row["error_code"], row["raw_data"]) for row in reversed_rejected] == [
        ("3", "DUPLICATE", before[0]["data"]),
    ]
    assert clean[0]["data"] == reversed_clean[0]["data"]
    assert clean[0]["data"]["student_code"] == "SV002"
    assert clean[0]["data"]["source_updated_at"] == datetime(2026, 1, 1)
    assert [first, duplicate] == before


def test_conflict_quarantines_key_without_mutating_source():
    records = [
        {"source_row": "2", "data": student(updated_at="2026-04-01T07:00:00+07:00")},
        {"source_row": "3", "data": student(full_name="Tên khác", updated_at="2026-04-01T00:00:00Z")},
        {"source_row": "4", "data": student(updated_at="2026-03-01T00:00:00Z")},
    ]
    before = deepcopy(records)
    assert normalize_student(records[0]["data"])["source_updated_at"] == datetime(2026, 4, 1)
    assert normalize_student(records[1]["data"])["source_updated_at"] == datetime(2026, 4, 1)
    expected = [(row["source_row"], "SOURCE_CONFLICT", row["data"]) for row in before]

    for ordered_records in (records, records[::-1]):
        clean, rejected = transform(ordered_records, "students")
        assert clean == []
        actual = [(row["source_row"], row["error_code"], row["raw_data"]) for row in rejected]
        assert sorted(actual, key=lambda row: row[0]) == expected
    assert records == before


def test_newest_valid_version_wins_over_older_and_invalid_newer_rows():
    older = {"source_row": "2", "data": student(updated_at="2026-03-01T00:00:00Z")}
    newest_valid = {"source_row": "3", "data": student(updated_at="2026-04-01T00:00:00Z")}
    invalid_newer = {"source_row": "4", "data": student(full_name="   ", updated_at="2026-05-01T00:00:00Z")}

    clean, rejected = transform([older, invalid_newer, newest_valid], "students")

    assert len(clean) == 1
    assert clean[0]["source_row"] == "3"
    assert clean[0]["data"]["source_updated_at"] == datetime(2026, 4, 1)
    actual = [(row["source_row"], row["error_code"]) for row in rejected]
    assert sorted(actual) == [("2", "SUPERSEDED"), ("4", "INVALID_NAME")]


@pytest.mark.parametrize(
    "updated_at",
    ["", "not-a-timestamp", "2026-04-01T00:00:00"],
    ids=["empty", "malformed", "missing-timezone"],
)
def test_invalid_source_version_is_rejected(updated_at):
    records = [{"source_row": "2", "data": student(updated_at=updated_at)}]

    clean, rejected = transform(records, "students")

    assert clean == []
    assert len(rejected) == 1
    assert rejected[0]["error_code"] == "INVALID_VERSION"


def test_distinct_payment_ids_for_same_student_are_kept():
    payment = {
        "student_code": " sv001 ",
        "amount": "10000",
        "payment_date": "2026-04-03",
        "updated_at": "2026-04-01T00:00:00Z",
    }
    records = [
        {"source_row": payment_id, "data": dict(payment, payment_id=payment_id)}
        for payment_id in ("PAY001", "PAY051")
    ]

    clean, rejected = transform(records, "payments")

    assert rejected == []
    assert len(clean) == 2
    assert {(row["data"]["payment_id"], row["data"]["student_code"]) for row in clean} == {
        ("PAY001", "SV001"),
        ("PAY051", "SV001"),
    }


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
