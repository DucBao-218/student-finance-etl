from copy import deepcopy

import pytest

from app.etl.reconcile import compare_snapshots, per_student


def snapshot():
    return {"students": [{"student_code": "SV001"}, {"student_code": "SV002"}],
            "payments": [{"payment_id": "PAY001", "student_code": "SV001", "amount": "10.10"},
                         {"payment_id": "PAY002", "student_code": "SV001", "amount": "20.20"}]}


def test_zero_payments_and_exact_decimal_totals():
    result = per_student(snapshot())
    assert result == [{"student_code": "SV001", "payment_count": 2, "total_amount": "30.30"},
                      {"student_code": "SV002", "payment_count": 0, "total_amount": "0.00"}]


def test_same_counts_and_total_do_not_hide_changed_transaction():
    before = snapshot()
    after = deepcopy(before)
    after["payments"][0]["payment_id"] = "PAY999"
    result = compare_snapshots(before, after)
    assert result["total_before"] == result["total_after"]
    assert result["per_student_unchanged"] is True
    assert result["target_unchanged"] is False
    assert result["changes"]["payments"]["added"] == ["PAY999"]


def test_snapshot_order_does_not_change_business_result():
    before = snapshot()
    after = {key: list(reversed(rows)) for key, rows in before.items()}
    assert compare_snapshots(before, after)["target_unchanged"] is True


@pytest.mark.parametrize("problem", ["duplicate_student", "duplicate_payment", "orphan"])
def test_invalid_keys_and_foreign_keys_are_reported(problem):
    value = snapshot()
    if problem == "duplicate_student":
        value["students"].append(value["students"][0])
    elif problem == "duplicate_payment":
        value["payments"].append(value["payments"][0])
    else:
        value["payments"][0]["student_code"] = "SV999"
    with pytest.raises(ValueError):
        per_student(value)
