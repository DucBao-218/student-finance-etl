"""Run the shared local checks in a consistent order on Windows/Linux."""
import argparse
import compileall
import shutil
import subprocess
import sys

from app.config import PROJECT_ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--junitxml", default=None)
    args = parser.parse_args()
    for folder in ("app", "scripts", "migrations"):
        if not compileall.compile_dir(PROJECT_ROOT / folder, quiet=1):
            raise SystemExit(1)
    command = [sys.executable, "-m", "pytest", "-q"]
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
