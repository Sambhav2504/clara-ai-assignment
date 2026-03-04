import json
from pathlib import Path
import csv

ACCOUNTS_DIR = Path("outputs/accounts")
SUMMARY_FILE = Path("outputs/summary.csv")

rows = []

for account in ACCOUNTS_DIR.iterdir():
    if account.is_dir():
        v1 = account / "v1" / "memo.json"
        v2 = account / "v2" / "memo.json"
        changes = account / "v2" / "changes.md"

        v1_exists = v1.exists()
        v2_exists = v2.exists()

        changed_fields = 0
        if changes.exists():
            with open(changes) as f:
                changed_fields = sum(1 for line in f if line.startswith("-"))

        rows.append([
            account.name,
            "Yes" if v1_exists else "No",
            "Yes" if v2_exists else "No",
            changed_fields
        ])

with open(SUMMARY_FILE, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Account", "v1 Generated", "v2 Generated", "Fields Changed"])
    writer.writerows(rows)

print(f"Summary generated at {SUMMARY_FILE}")