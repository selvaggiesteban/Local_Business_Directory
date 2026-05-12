import csv
import os
from datetime import datetime
from pathlib import Path
from typing import Set

# Configuration
SUPPRESSION_FILE = "suppression_list.csv"

def load_suppression_list(filename: str = SUPPRESSION_FILE) -> Set[str]:
    """Load suppressed email addresses from file."""
    suppressed = set()
    path = Path(filename)

    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if row and not row[0].startswith("#"):
                    suppressed.add(row[0].strip().lower())

    return suppressed


def add_to_suppression_list(email: str, reason: str, filename: str = SUPPRESSION_FILE):
    """Add an email to the suppression list."""
    path = Path(filename)
    file_exists = path.exists()

    with open(path, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["email", "reason", "date_added"])
        writer.writerow([email.lower(), reason, datetime.now().isoformat()])
