#!/usr/bin/env python

import csv
import sqlite3
from pathlib import Path

# TEST WITH NEW CONSTANTS!

CSV_FILE = "../data/zi-database/ru/9001-9574-ru.csv"
DATABASE = "../data/zi-database/hanzi.sqlite"
TABLE = "hanzi"
EMPTY_AS_NULL = True     # store an empty CSV value as NULL instead of ''

SCRIPT_DIR = Path(__file__).resolve().parent
CSV_PATH = (SCRIPT_DIR / CSV_FILE).resolve()
DB_PATH = (SCRIPT_DIR / DATABASE).resolve()

if not CSV_PATH.is_file():
    raise SystemExit(f"CSV file not found: {CSV_PATH}")

# Without this check, sqlite3 would silently create a new empty database
if not DB_PATH.is_file():
    raise SystemExit(f"Database not found: {DB_PATH}")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

sql = (
    f'UPDATE "{TABLE}" '
    f'SET "translation" = ?, "etymology_hint" = ? '
    f'WHERE "rank" = ?'
)

read_count = 0
updated_count = 0
seen = set()
bad_rows = []
duplicates = []
no_row = []


def clean(value):
    if EMPTY_AS_NULL and value == "":
        return None
    return value


# utf-8-sig also accepts files saved with a BOM (spreadsheet programs add one)
with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
    reader = csv.reader(f)

    for line_number, row in enumerate(reader, start=1):
        if not row:
            continue  # blank line

        read_count += 1

        if len(row) != 3:
            bad_rows.append((line_number, f"expected 3 fields, found {len(row)}"))
            continue

        try:
            rank = int(row[0].strip())
        except ValueError:
            bad_rows.append((line_number, f"rank is not an integer: {row[0]!r}"))
            continue

        if rank in seen:
            duplicates.append((line_number, rank))
            continue
        seen.add(rank)

        cursor.execute(sql, (clean(row[1]), clean(row[2]), rank))

        if cursor.rowcount == 0:
            no_row.append((line_number, rank))
        else:
            updated_count += 1

conn.commit()
conn.close()

print(f"CSV rows read: {read_count}")
print(f"Rows updated: {updated_count}")

if bad_rows:
    print(f"\nRows skipped, malformed ({len(bad_rows)}):")
    for line_number, message in bad_rows:
        print(f"  line {line_number}: {message}")

if duplicates:
    print(f"\nRows skipped, rank already seen earlier in the file ({len(duplicates)}):")
    for line_number, rank in duplicates:
        print(f"  line {line_number}: rank {rank}")

if no_row:
    print(f"\nNo row with this rank in the table ({len(no_row)}):")
    for line_number, rank in no_row:
        print(f"  line {line_number}: rank {rank}")
