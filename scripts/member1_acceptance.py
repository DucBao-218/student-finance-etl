"""Run real HTTP/MySQL Member 1 acceptance in the dedicated marked sandbox only.

Requires compose.member1.yaml, a fresh business target, and the dev dependencies.
Faults and fixture changes are restricted to that sandbox; never resets a target.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import platform
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import httpx
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import DBAPIError

from app.config import PROJECT_ROOT
from app.db.migrate import upgrade_schema
from app.etl.artifacts import write_json
from app.etl.reconcile import compare_snapshots, per_student
from scripts.verify_rerun import response_json, wait_for_run


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def source_urls():
    return {
        "admin": os.environ.get("MEMBER1_ADMIN_DATABASE_URL", "mysql+pymysql://root:member1_demo_only@127.0.0.1:33033"),
        "source": os.environ.get("MEMBER1_SOURCE_DATABASE_URL", "mysql+pymysql://etl_reader:reader_demo@127.0.0.1:33033/finance_source"),
        "target": os.environ.get("MEMBER1_TARGET_DATABASE_URL", "mysql+pymysql://etl_writer:writer_demo@127.0.0.1:33033/integration_target"),
    }


class Acceptance:
    def __init__(self, client, engines, output, timeout):
        self.client, self.engines, self.output, self.timeout = client, engines, output, timeout
        self.report = {"owner": "Lâm Đức Bảo - B24DCCC033", "execution": "automated real HTTP and MySQL",
                       "started_at": datetime.now(timezone.utc).isoformat(), "cases": {},
                       "independent_review": {"Nam": "pending", "Nguyen": "pending"},
                       "visual_browser_review": "pending", "machine_checks_passed": False}

    def save(self, name, value):
        write_json(self.output, name, value)

    def upload(self, content):
        response = self.client.post("/api/uploads/students", files={"file": ("students.csv", content, "text/csv")})
        return response_json(response)["upload_id"]

    def start(self, upload_id):
        response = self.client.post("/api/runs", json={"upload_id": upload_id})
        return response_json(response)["run_id"]

    def capture(self, run_id, successful=True):
        if successful:
            run = wait_for_run(self.client, run_id, self.timeout)
        else:
            deadline = time.monotonic() + self.timeout
            while True:
                run = response_json(self.client.get(f"/api/runs/{run_id}"))
                if run["status"] not in {"queued", "running"}:
                    break
                if time.monotonic() >= deadline:
                    raise TimeoutError("Failure case did not finish")
                time.sleep(0.2)
        artifacts = {}
        artifact_download_status = None
        artifact_response = self.client.get(f"/api/runs/{run_id}/artifacts")
        if successful:
            files = response_json(artifact_response)
            for name in files:
                data = response_json(self.client.get(f"/api/runs/{run_id}/artifacts/{name}"))
                artifacts[name] = data
                self.save(f"runs/{run_id}/{name}", data)
        else:
            require(artifact_response.status_code == 409,
                    f"Expected artifacts to be unavailable for failed run {run_id}, got {artifact_response.status_code}")
            download_response = self.client.get(f"/api/runs/{run_id}/artifacts/summary.json")
            require(download_response.status_code == 409,
                    f"Expected artifact download to be blocked for failed run {run_id}, got {download_response.status_code}")
            artifact_download_status = download_response.status_code
        rejected = response_json(self.client.get(f"/api/runs/{run_id}/rejections"))
        actions = response_json(self.client.get(f"/api/runs/{run_id}/actions"))
        capture = {
            "run": run, "artifacts": artifacts,
            "artifact_listing_status": artifact_response.status_code,
            "artifact_download_status": artifact_download_status,
            "artifacts_unavailable": artifact_response.json().get("detail") if artifact_response.status_code == 409 else None,
            "rejections": rejected, "actions": actions,
        }
        self.save(f"runs/{run_id}/api.json", capture)
        with self.engines["target"].connect() as connection:
            require(connection.scalar(text("SELECT COUNT(*) FROM etl_runs WHERE run_id=:id"), {"id": run_id}) == 1,
                    "HTTP server and configured target are not the same sandbox")
        return capture

    def case(self, name, checks, **details):
        passed = all(checks.values())
        result = {"passed": passed, "checks": checks, **details}
        self.report["cases"][name] = result
        self.save(f"cases/{name}.json", result)
        self.save("report.json", self.report)
        require(passed, f"Acceptance case failed: {name}")
        print(f"PASS {name}", flush=True)

    def environment(self):
        with self.engines["admin"].connect() as connection:
            marker = connection.scalar(text("SELECT label FROM member1_control.environment_marker WHERE marker_id=1"))
            require(marker == "B24DCCC033-Bao-sandbox", "Refusing to change an unmarked environment")
            server_id = connection.scalar(text("SELECT @@server_uuid"))
        details = {"python": platform.python_version(), "platform": platform.platform(), "marker": marker,
                   "base_url": str(self.client.base_url), "databases": {}}
        for role in ("source", "target"):
            with self.engines[role].connect() as connection:
                require(connection.scalar(text("SELECT @@server_uuid")) == server_id, "Sandbox database servers differ")
                database = connection.scalar(text("SELECT DATABASE()"))
                require(database == {"source": "finance_source", "target": "integration_target"}[role], "Unexpected database")
                inspector = inspect(connection)
                details["databases"][role] = {
                    "name": database, "mysql_version": connection.scalar(text("SELECT VERSION()")),
                    "tables": {table: {"columns": [{"name": c["name"], "type": str(c["type"]), "nullable": c["nullable"]}
                                                    for c in inspector.get_columns(table)],
                                        "primary_key": inspector.get_pk_constraint(table)["constrained_columns"],
                                        "foreign_keys": inspector.get_foreign_keys(table)}
                               for table in inspector.get_table_names()},
                }
        with self.engines["target"].connect() as connection:
            counts = [connection.scalar(text(f"SELECT COUNT(*) FROM {table}")) for table in ("students", "payments")]
        require(counts == [0, 0], "Use a fresh Member 1 sandbox target. This command never resets existing data.")
        self.save("environment.json", details)
        denied = False
        try:
            with self.engines["source"].begin() as connection:
                connection.execute(text("UPDATE payments_source SET amount=amount WHERE 1=0"))
        except DBAPIError as exc:
            denied = exc.orig.args[0] == 1142
        health = response_json(self.client.get("/api/health"))
        self.case("D1-01", {"source_write_denied": denied, "health_ready": health["ready"], "empty_target": counts == [0, 0]},
                  environment_file="environment.json")

    def baseline(self, content):
        upload_id = self.upload(content)
        first = self.capture(self.start(upload_id))
        self.baseline_snapshot = first["artifacts"]["load/target_snapshot.json"]
        expected = json.loads((PROJECT_ROOT / "data/expected/baseline.json").read_text())
        with (PROJECT_ROOT / "data/expected/record-outcomes.csv").open(encoding="utf-8") as stream:
            manifest = list(csv.DictReader(stream))
        expected_errors = {(r["source"], r["source_row"], r["expected_error"]) for r in manifest if r["expected_outcome"] == "rejected"}
        actual_errors = {(r["source"], r["source_row"], r["error_code"]) for r in first["rejections"]}
        groups = per_student(self.baseline_snapshot)
        sv001 = next(row for row in groups if row["student_code"] == "SV001")
        self.case("KT1-KT2", {
            "counts_match_expected": all(first["run"]["stats"][key] == expected[key] for key in (
                "input_students", "input_payments", "clean_students", "clean_payments", "rejected", "target_students", "target_payments")),
            "all_rejection_locations_match": expected_errors == actual_errors and len(first["rejections"]) == len(expected_errors),
            "first_run_actions": first["run"]["stats"]["actions"] == expected["first_run_actions"],
            "sv001_two_distinct_payments": sv001["payment_count"] == 2 and sv001["total_amount"] == "520000.00",
            "all_source_rows_accounted": len(manifest) == 120,
        }, run_id=first["run"]["run_id"], per_student=groups)
        second = self.capture(self.start(upload_id))
        comparison = compare_snapshots(self.baseline_snapshot, second["artifacts"]["load/target_snapshot.json"])
        self.case("KT3", {
            "sources_unchanged": all(first["artifacts"][f"extract/{entity}_raw.json"] == second["artifacts"][f"extract/{entity}_raw.json"] for entity in ("students", "payments")),
            "target_unchanged": comparison["target_unchanged"],
            "per_student_unchanged": comparison["per_student_unchanged"],
            "total_matches_independent_answer": comparison["total_after"] == expected["total_amount"],
            "second_run_actions": second["run"]["stats"]["actions"] == expected["second_run_actions"],
        }, run_ids=[first["run"]["run_id"], second["run"]["run_id"]], comparison=comparison)
        with self.engines["target"].connect() as connection:
            before = {table: connection.scalar(text(f"SELECT COUNT(*) FROM {table}")) for table in ("students", "payments", "etl_runs", "etl_rejections", "etl_load_results")}
        upgrade_schema(self.engines["target"])
        with self.engines["target"].connect() as connection:
            after = {table: connection.scalar(text(f"SELECT COUNT(*) FROM {table}")) for table in before}
        self.case("D1-01-migration-repeat", {"all_row_counts_preserved": before == after}, before=before, after=after)
        return upload_id

    def payment_version(self, amount, version):
        with self.engines["admin"].begin() as connection:
            connection.execute(text("UPDATE finance_source.payments_source SET amount=:amount, updated_at=:version WHERE payment_id='PAY001'"),
                               {"amount": amount, "version": version})

    def updates(self, content):
        records = list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))
        for record in records:
            if record["student_code"] == "SV005":
                record["full_name"] = "Sinh vien gia lap 005 cap nhat"
                record["updated_at"] = "2026-04-01T00:00:00Z"
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
        self.variant = stream.getvalue().encode("utf-8")
        (self.output / "students-kt4.csv").write_bytes(self.variant)
        self.variant_upload = self.upload(self.variant)
        previous_snapshot = self.baseline_snapshot
        cases = [
            ("KT4a", "12345", "2026-04-01T00:00:00Z", {"updated": 2, "unchanged": 101, "rejected": 2}, 17),
            ("KT4b", "99999", "2026-04-01T00:00:00Z", {"conflict": 1, "unchanged": 102, "rejected": 2}, 18),
            ("KT4c", "10000", "2026-03-01T00:00:00Z", {"stale": 1, "unchanged": 102, "rejected": 2}, 17),
            ("KT4d-version-only", "12345", "2026-04-02T00:00:00Z", {"version_only": 1, "unchanged": 102, "rejected": 2}, 17),
        ]
        for name, amount, version, actions, rejected in cases:
            self.payment_version(amount, version)
            captured = self.capture(self.start(self.variant_upload))
            snapshot = captured["artifacts"]["load/target_snapshot.json"]
            comparison = compare_snapshots(previous_snapshot, snapshot)
            payment = next(row for row in snapshot["payments"] if row["payment_id"] == "PAY001")
            student = next(row for row in snapshot["students"] if row["student_code"] == "SV005")
            self.case(name, {"actions": captured["run"]["stats"]["actions"] == actions,
                             "rejections": captured["run"]["stats"]["rejected"] == rejected,
                             "payment_preserved_or_updated": payment["amount"] == "12345.00",
                             "student_updated": student["full_name"] == "Sinh vien gia lap 005 cap nhat",
                             "stable_counts": len(snapshot["students"]) == 49 and len(snapshot["payments"]) == 54,
                             "expected_total": comparison["total_after"] == "16312345.00"},
                      run_id=captured["run"]["run_id"], source_change={"payment_id": "PAY001", "amount": amount, "updated_at": version},
                      before=previous_snapshot, after=snapshot, comparison=comparison)
            previous_snapshot = snapshot
        self.current_snapshot = previous_snapshot

    def faults(self):
        # A real SQL failure after student updates must roll back the whole Load.
        records = list(csv.DictReader(io.StringIO(self.variant.decode("utf-8"))))
        for row in records:
            if row["student_code"] == "SV005":
                row["full_name"], row["updated_at"] = "ROLLBACK PROBE", "2026-05-01T00:00:00Z"
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
        faulty_upload = self.upload(stream.getvalue().encode("utf-8"))
        self.payment_version("22222", "2026-05-01T00:00:00Z")
        try:
            with self.engines["admin"].begin() as connection:
                connection.execute(text("CREATE TRIGGER integration_target.member1_rollback_probe BEFORE UPDATE ON integration_target.payments FOR EACH ROW SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Member1 rollback verification'"))
            failed = self.capture(self.start(faulty_upload), successful=False)
        finally:
            with self.engines["admin"].begin() as connection:
                connection.execute(text("DROP TRIGGER IF EXISTS integration_target.member1_rollback_probe"))
            self.payment_version("12345", "2026-04-02T00:00:00Z")
        with self.engines["target"].connect() as connection:
            actual_name = connection.scalar(text("SELECT full_name FROM students WHERE student_code='SV005'"))
            actual_amount = str(connection.scalar(text("SELECT amount FROM payments WHERE payment_id='PAY001'")))
        self.case("D1-05-rollback", {"failed_at_load": failed["run"]["status"] == "failed" and failed["run"]["current_step"] == "load",
                                       "student_update_rolled_back": actual_name == "Sinh vien gia lap 005 cap nhat",
                                       "payment_unchanged": actual_amount == "12345.00", "no_committed_load_actions": failed["actions"] == [],
                                       "transform_audit_preserved": len(failed["rejections"]) == 15}, run_id=failed["run"]["run_id"])

        # Source unavailable is a missing-table SQL fault, not a network outage claim.
        with self.engines["admin"].begin() as connection:
            connection.execute(text("RENAME TABLE finance_source.payments_source TO finance_source.member1_source_unavailable"))
        try:
            missing = self.capture(self.start(self.variant_upload), successful=False)
        finally:
            with self.engines["admin"].begin() as connection:
                connection.execute(text("RENAME TABLE finance_source.member1_source_unavailable TO finance_source.payments_source"))
        self.case("D1-05-source-unavailable", {"failed_at_extract": missing["run"]["status"] == "failed" and missing["run"]["current_step"] == "extract",
                                                 "no_load_actions": missing["actions"] == []},
                  run_id=missing["run"]["run_id"], injected_fault="source table temporarily unavailable; not a network disconnect")

        # Hold source reads long enough to issue a competing real HTTP start.
        with self.engines["admin"].connect() as holder:
            holder.execute(text("LOCK TABLES finance_source.payments_source WRITE"))
            try:
                first_id = self.start(self.variant_upload)
                second_response = self.client.post("/api/runs", json={"upload_id": self.variant_upload})
            finally:
                holder.execute(text("UNLOCK TABLES"))
        completed = self.capture(first_id)
        comparison = compare_snapshots(self.current_snapshot, completed["artifacts"]["load/target_snapshot.json"])
        self.case("D1-05-concurrency", {"first_accepted_second_rejected": second_response.status_code == 409,
                                           "first_completed": completed["run"]["status"] == "completed",
                                           "business_snapshot_unchanged": comparison["target_unchanged"]},
                  run_id=first_id, second_request_status=second_response.status_code,
                  final_comparison=comparison)

    def execute(self):
        try:
            self.environment()
            content = (PROJECT_ROOT / "data/samples/students.csv").read_bytes()
            self.report["input_sha256"] = hashlib.sha256(content).hexdigest()
            self.baseline(content)
            self.updates(content)
            self.faults()
            self.report["machine_checks_passed"] = True
        except Exception as exc:
            self.report["execution_error"] = type(exc).__name__
            raise
        finally:
            self.report["finished_at"] = datetime.now(timezone.utc).isoformat()
            self.save("report.json", self.report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:18033")
    parser.add_argument("--timeout", type=int, default=90)
    args = parser.parse_args()
    output = PROJECT_ROOT / "evidence/member-1" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8])
    output.mkdir(parents=True)
    engines = {key: create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 5}) for key, url in source_urls().items()}
    try:
        with httpx.Client(base_url=args.base_url, timeout=15, trust_env=False) as client:
            acceptance = Acceptance(client, engines, output, args.timeout)
            acceptance.execute()
            # Keep the CLI success line printable even on Windows CP1252 when
            # the checkout's parent directory contains Vietnamese characters.
            print(f"PASS Member 1 machine checks: {(output / 'report.json').relative_to(PROJECT_ROOT).as_posix()}")
    finally:
        for engine in engines.values():
            engine.dispose()


if __name__ == "__main__":
    main()
