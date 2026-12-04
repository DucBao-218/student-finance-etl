"""Business-data reconciliation, shared by Member 1 reports and rerun checks."""
from decimal import Decimal


def per_student(snapshot: dict) -> list[dict]:
    totals = {}
    for student in snapshot["students"]:
        code = student["student_code"]
        if code in totals:
            raise ValueError(f"Duplicate student key: {code}")
        totals[code] = dict(student_code=code, payment_count=0, total_amount=Decimal("0"))
    payment_keys = set()
    for payment in snapshot["payments"]:
        key, code = payment["payment_id"], payment["student_code"]
        if key in payment_keys:
            raise ValueError(f"Duplicate payment key: {key}")
        payment_keys.add(key)
        if code not in totals:
            raise ValueError(f"Payment {key} references unknown student {code}")
        totals[code]["payment_count"] += 1
        totals[code]["total_amount"] += Decimal(str(payment["amount"]))
    return [{**totals[code], "total_amount": format(totals[code]["total_amount"], ".2f")}
            for code in sorted(totals)]


def compare_snapshots(first: dict, second: dict) -> dict:
    """Compare complete records by key; equal row counts/totals alone are insufficient."""
    before, after = per_student(first), per_student(second)
    changes = {}
    for entity, key in (("students", "student_code"), ("payments", "payment_id")):
        left = {row[key]: row for row in first[entity]}
        right = {row[key]: row for row in second[entity]}
        changes[entity] = {
            "added": sorted(right.keys() - left.keys()),
            "removed": sorted(left.keys() - right.keys()),
            "changed": sorted(k for k in left.keys() & right.keys() if left[k] != right[k]),
        }
    unchanged = all(not keys for change in changes.values() for keys in change.values())
    return {"target_unchanged": unchanged, "per_student_unchanged": before == after,
            "changes": changes, "per_student_before": before, "per_student_after": after,
            "total_before": format(sum((Decimal(r["total_amount"]) for r in before), Decimal("0")), ".2f"),
            "total_after": format(sum((Decimal(r["total_amount"]) for r in after), Decimal("0")), ".2f")}
