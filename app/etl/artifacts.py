import json
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

REQUIRED_ARTIFACTS = (
    "extract/students_raw.json", "extract/payments_raw.json",
    "transform/students_clean.json", "transform/payments_clean.json", "transform/rejected.json",
    "load/actions.json", "load/target_snapshot.json", "summary.json",
)


def artifacts_complete(root: Path) -> bool:
    return all((root / name).is_file() for name in REQUIRED_ARTIFACTS)


def json_value(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Cannot encode {type(value).__name__}")


def write_json(root: Path, relative: str, value):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=json_value), encoding="utf-8")
    temporary.replace(path)
