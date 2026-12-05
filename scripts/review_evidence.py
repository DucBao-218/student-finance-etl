"""Independently check acceptance files, without importing ETL/reconcile code.

Reads either a collector directory or its ZIP; never connects to a database.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile


def review(read, manifest_path):
    load = lambda name: json.loads(read(name))
    report = load("report.json")
    assert report["machine_checks_passed"]
    assert all(case["passed"] for case in report["cases"].values())
    first_id, second_id = report["cases"]["KT3"]["run_ids"]
    first, second = [load(f"runs/{run_id}/api.json") for run_id in (first_id, second_id)]
    artifacts = first["artifacts"]
    raw = {entity: artifacts[f"extract/{entity}_raw.json"] for entity in ("students", "payments")}
    clean = {entity: artifacts[f"transform/{entity}_clean.json"] for entity in raw}
    assert [len(raw[e]) for e in raw] == [60, 60]
    assert [len(clean[e]) for e in clean] == [49, 56]
    with manifest_path.open(encoding="utf-8") as stream:
        manifest = list(csv.DictReader(stream))
    expected = Counter((r["source"], r["source_row"], r["expected_error"])
                       for r in manifest if r["expected_outcome"] == "rejected")
    rejected = first["rejections"]
    actual = Counter((r["source"], r["source_row"], r["error_code"]) for r in rejected)
    assert len(manifest) == 120 and len(rejected) == 17 and actual == expected
    original = {(entity, r["source_row"]): r["data"] for entity, rows in raw.items() for r in rows}
    for row in rejected:
        assert row["raw_data"] == original[row["source"], row["source_row"]]
        assert row["reason"]
    for entity in raw:
        source_ids = {r["source_row"] for r in raw[entity]}
        clean_ids = {r["source_row"] for r in clean[entity]}
        rejected_ids = {r["source_row"] for r in rejected
                        if r["source"] == entity and r["error_code"] != "UNKNOWN_STUDENT"}
        assert len(source_ids) == 60 and not clean_ids & rejected_ids
        assert source_ids == clean_ids | rejected_ids
    assert first["run"]["stats"]["actions"] == {"inserted": 103, "rejected": 2}
    assert second["run"]["stats"]["actions"] == {"unchanged": 103, "rejected": 2}
    assert len(first["actions"]) == len(second["actions"]) == 105

    def inspect_snapshot(snapshot):
        students, payments = snapshot["students"], snapshot["payments"]
        student_keys = [r["student_code"] for r in students]
        payment_keys = [r["payment_id"] for r in payments]
        assert len(student_keys) == len(set(student_keys)) == 49
        assert len(payment_keys) == len(set(payment_keys)) == 54
        assert all(r["student_code"] in student_keys for r in payments)
        assert all(r["source_updated_at"] for r in students + payments)
        totals = {key: {"payment_count": 0, "total": Decimal(0)} for key in student_keys}
        for row in payments:
            totals[row["student_code"]]["payment_count"] += 1
            totals[row["student_code"]]["total"] += Decimal(row["amount"])
        return totals, sum((Decimal(r["amount"]) for r in payments), Decimal(0))

    snapshot = artifacts["load/target_snapshot.json"]
    other = second["artifacts"]["load/target_snapshot.json"]
    totals, total = inspect_snapshot(snapshot)
    assert total == Decimal("16310000.00")
    assert totals == inspect_snapshot(other)[0]
    for entity, key in (("students", "student_code"), ("payments", "payment_id")):
        assert {r[key]: r for r in snapshot[entity]} == {r[key]: r for r in other[entity]}
    assert totals["SV001"] == {"payment_count": 2, "total": Decimal("520000.00")}
    assert {r["payment_id"] for r in snapshot["payments"] if r["student_code"] == "SV001"} == {"PAY001", "PAY051"}
    hashes = {}
    for name in ("extract/students_raw.json", "extract/payments_raw.json", "load/target_snapshot.json"):
        values = [hashlib.sha256(read(f"runs/{run_id}/{name}")).hexdigest() for run_id in (first_id, second_id)]
        assert values[0] == values[1]
        hashes[name] = values

    variants = []
    for case, action in (("KT4a", "updated"), ("KT4b", "conflict"), ("KT4c", "stale"), ("KT4d-version-only", "version_only")):
        run_id = report["cases"][case]["run_id"]
        captured = load(f"runs/{run_id}/api.json")
        target = captured["artifacts"]["load/target_snapshot.json"]
        assert inspect_snapshot(target)[1] == Decimal("16312345.00")
        pay = next(r for r in target["payments"] if r["payment_id"] == "PAY001")
        assert Decimal(pay["amount"]) == Decimal("12345.00")
        assert captured["run"]["stats"]["actions"][action] == (2 if case == "KT4a" else 1)
        variants.append({"case": case, "run_id": run_id, "action": action, "payment_version": pay["source_updated_at"]})
    assert variants[0]["payment_version"] == variants[1]["payment_version"] == variants[2]["payment_version"]
    assert variants[3]["payment_version"] > variants[2]["payment_version"]
    for case, step in (("D1-05-rollback", "load"), ("D1-05-source-unavailable", "extract")):
        captured = load(f"runs/{report['cases'][case]['run_id']}/api.json")
        assert captured["run"]["status"] == "failed" and captured["run"]["current_step"] == step
        assert captured["actions"] == []
        assert captured["artifact_listing_status"] == captured["artifact_download_status"] == 409
    return {
        "passed": True, "executor": "Codex, delegated technical cross-review; no personal signatures",
        "method": "Independent stdlib checks; no ETL or reconcile imports; source files reread",
        "cases": 11, "baseline_runs": [first_id, second_id], "rows": {"raw": [60, 60], "clean": [49, 56], "target": [49, 54], "rejected": 17},
        "total": str(total), "per_student": {k: {"payment_count": v["payment_count"], "total": str(v["total"])} for k, v in totals.items()},
        "baseline_file_sha256": hashes, "version_cases": variants,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--evidence", type=Path)
    group.add_argument("--archive", type=Path)
    parser.add_argument("--manifest", type=Path, default=Path("data/expected/record-outcomes.csv"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.archive:
        with ZipFile(args.archive) as archive:
            result = review(archive.read, args.manifest)
    else:
        result = review(lambda name: (args.evidence / name).read_bytes(), args.manifest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("PASS independent evidence review")


if __name__ == "__main__":
    main()
