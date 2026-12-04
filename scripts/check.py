"""Run the shared local checks in a consistent order on Windows/Linux."""
import argparse
import compileall
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from app.config import PROJECT_ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--junitxml", default=None)
    args = parser.parse_args()
    for folder in ("app", "scripts", "migrations"):
        if not compileall.compile_dir(PROJECT_ROOT / folder, quiet=1):
            raise SystemExit(1)
    # Each caller owns a fresh directory. Never reuse/delete a shared system
    # pytest temp root or a cache created by another Windows security context.
    results_dir = PROJECT_ROOT / "test-results"
    results_dir.mkdir(parents=True, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix="check-", dir=results_dir))
    print(f"Pytest working directory: {run_dir}", flush=True)
    command = [
        sys.executable, "-m", "pytest", "-q",
        f"--basetemp={run_dir / 'tmp'}",
        "-o", f"cache_dir={run_dir / 'cache'}",
    ]
    if args.junitxml:
        command.append(f"--junitxml={args.junitxml}")
    subprocess.run(command, cwd=PROJECT_ROOT, check=True)
    node = shutil.which("node")
    if node:
        subprocess.run([node, "--check", "app/static/app.js"], cwd=PROJECT_ROOT, check=True)
    else:
        print("SKIP JavaScript syntax: Node.js not installed (CI performs this check).")
    print("Shared local checks passed.")


if __name__ == "__main__":
    main()
