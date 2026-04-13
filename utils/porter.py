import csv
from pathlib import Path


def export_vault(data: dict, filepath: str = "data/export.csv") -> None:
    # Warning — exported CSV is NOT encrypted
    # only use for backup purposes, delete after importing elsewhere
    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["site", "username", "password"])  # header

        for site, entry in data.items():
            writer.writerow([site, entry["username"], entry["password"]])

    print(f"  Exported {len(data)} entries to {filepath}")


def import_vault(filepath: str) -> dict:
    path = Path(filepath)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    imported = {}

    with open(filepath, "r", newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            # Skip rows missing required fields
            if not row.get("site") or not row.get("username") or not row.get("password"):
                continue

            imported[row["site"]] = {
                "username": row["username"],
                "password": row["password"]
            }

    return imported