"""Deterministic synthetic fixtures. Does not connect to or reset any database."""
import csv
from app.config import PROJECT_ROOT

ROOT = PROJECT_ROOT
FIELDS = ["student_code", "full_name", "birth_date", "email", "updated_at"]


def student(number):
    return dict(student_code=f"SV{number:03}", full_name=f"Sinh viên giả lập {number:03}",
                birth_date=f"{number % 28 + 1:02}/01/2004", email=f"sv{number:03}@example.test",
                updated_at="2026-01-01T00:00:00Z")


def main():
    directory = ROOT / "data" / "samples"
    directory.mkdir(parents=True, exist_ok=True)
    rows = [student(n) for n in range(1, 51)]
    rows.extend([
        student(1),
        {**student(2), "student_code": " sv002 ", "full_name": " Sinh viên  giả lập 002 "},
        {**student(51), "birth_date": "31/02/2004"},
        {**student(52), "student_code": ""},
        {**student(53), "email": "invalid-email"},
        {**student(3), "email": "old@example.test", "updated_at": "2025-01-01T00:00:00Z"},
        {**student(4), "email": "new004@example.test", "updated_at": "2026-02-01T00:00:00Z"},
        {**student(49), "full_name": "Tên xung đột"},
        {**student(54), "updated_at": "2026-01-01"},
        {**student(55), "full_name": ""},
    ])
    with (directory / "students.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    payments = []
    for n in range(1, 61):
        code = f" sv{(n - 1) % 50 + 1:03} "
        amount, date = str(n * 10000), "01/03/2026"
        if n == 10:
            amount = "-100"
        elif n == 20:
            amount = "0"
        elif n == 30:
            date = "31/02/2026"
        elif n == 40:
            code = "SV999"
        elif n == 50:
            amount = "not-a-number"
        payments.append((f"PAY{n:03}", code, amount, date, "2026-03-01T00:00:00Z"))
    sql = "USE finance_source;\nINSERT INTO payments_source (payment_id, student_code, amount, payment_date, updated_at) VALUES\n"
    sql += ",\n".join("(" + ", ".join("'" + v.replace("'", "''") + "'" for v in row) + ")" for row in payments)
    sql += ";\n"
    (ROOT / "sql" / "003_seed.sql").write_text(sql, encoding="utf-8")
    print("Generated 60 CSV rows and 60 source payments. No database was modified.")


if __name__ == "__main__":
    main()
