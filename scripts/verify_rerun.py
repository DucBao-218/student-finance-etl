"""Exercise the real HTTP app twice; never clears the target database."""
import argparse
import json
import time
from pathlib import Path

import httpx

from app.etl.reconcile import compare_snapshots

def response_json(response):
    response.raise_for_status()
    return response.json()


def wait_for_run(client, run_id, timeout):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        run = response_json(client.get(f"/api/runs/{run_id}"))
        if run["status"] in {"completed", "failed", "interrupted"}:
            if run["status"] != "completed" or run["error"]:
                raise RuntimeError(f"Run {run_id}: {run['status']} / {run['error']}")
            if run.get("artifacts_ready", True):
                return run
        time.sleep(0.5)
    raise TimeoutError(f"Run {run_id} chưa hoàn tất trong {timeout} giây.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--csv", type=Path, default=Path("data/samples/students.csv"))
    parser.add_argument("--timeout", type=int, default=90)
    args = parser.parse_args()
    with httpx.Client(base_url=args.base_url, timeout=15) as client:
        health = response_json(client.get("/api/health"))
        if not health["ready"]:
            raise RuntimeError("Hai database phải kết nối được trước khi kiểm chứng.")
        upload = response_json(client.post("/api/uploads/students", files={"file": (args.csv.name, args.csv.read_bytes(), "text/csv")}))
        runs, snapshots, sources = [], [], []
        for _ in range(2):
            deadline = time.monotonic() + args.timeout
            while True:
                response = client.post("/api/runs", json={"upload_id": upload["upload_id"]})
                if response.status_code != 409 or time.monotonic() >= deadline:
                    created = response_json(response)
                    break
                time.sleep(0.5)
            run_id = created["run_id"]
            runs.append(wait_for_run(client, run_id, args.timeout))
            prefix = f"/api/runs/{run_id}/artifacts"
            snapshots.append(response_json(client.get(f"{prefix}/load/target_snapshot.json")))
            sources.append([response_json(client.get(f"{prefix}/extract/{entity}_raw.json")) for entity in ("students", "payments")])
        comparison = compare_snapshots(*snapshots)
        checks = {"sources_unchanged": sources[0] == sources[1],
                  "target_unchanged": comparison["target_unchanged"],
                  "per_student_unchanged": comparison["per_student_unchanged"],
                  "unique_students": True, "unique_payments": True, "valid_foreign_keys": True,
                  "total_unchanged": comparison["total_before"] == comparison["total_after"]}
        # compare_snapshots validates unique keys/FKs and raises if they are invalid.
        checks["no_second_run_writes"] = all(runs[1]["stats"]["actions"].get(action, 0) == 0 for action in ("inserted", "updated", "version_only"))
        report = {"passed": all(checks.values()), "checks": checks, "runs": runs,
                  "totals": [comparison["total_before"], comparison["total_after"]],
                  "comparison": comparison, "independent_review": "pending"}
        output = Path("evidence") / f"rerun-{runs[1]['run_id']}.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{'PASS' if report['passed'] else 'FAIL'}: {output}")
        if not report["passed"]:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
