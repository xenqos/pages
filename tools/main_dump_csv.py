#!/usr/bin/env python

#!/usr/bin/env python

import csv
import re
import sqlite3
from pathlib import Path

# TEST WITH NEW CONSTANTS!

RANGE = "9001-9574"                  # rank range to dump, inclusive: 'first-last'
DATABASE = "../data/zi-database/hanzi.sqlite"
TABLE = "hanzi"
OUTPUT = f"./{RANGE}-en.csv"

SCRIPT_DIR = Path(__file__).resolve().parent
DB_PATH = (SCRIPT_DIR / DATABASE).resolve()
OUTPUT_PATH = (SCRIPT_DIR / OUTPUT).resolve()

match = re.fullmatch(r"\s*(\d+)\s*-\s*(\d+)\s*", RANGE)
if not match:
    raise SystemExit(f"Invalid RANGE '{RANGE}'. Expected a string like '1-500'.")

first, last = int(match.group(1)), int(match.group(2))
if first > last:
    raise SystemExit(f"Invalid RANGE '{RANGE}': the first number is greater than the last.")

conn = sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)
cursor = conn.cursor()

cursor.execute(
    f'SELECT "rank", "translation", "etymology_hint" '
    f'FROM "{TABLE}" WHERE "rank" BETWEEN ? AND ? ORDER BY "rank"',
    (first, last),
)

written = 0

with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
    # QUOTE_NONNUMERIC: every string is in double quotes, numbers are not
    writer = csv.writer(f, quoting=csv.QUOTE_NONNUMERIC, lineterminator="\n")

    for rank, translation, etymology_hint in cursor:
        writer.writerow([
            rank,
            "" if translation is None else translation,        # NULL -> ""
            "" if etymology_hint is None else etymology_hint,  # NULL -> ""
        ])
        written += 1

conn.close()

print(f"Rows written: {written}")
print(f"File: {OUTPUT_PATH}")
