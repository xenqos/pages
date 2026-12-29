#!/usr/bin/env python

import csv
import os
import re
import sqlite3

RANGE = "1-500"

FILE_DATABASE = "../data/zi-database/zi.sqlite"
TABLE = "hanzi"

# Columns to dump, in CSV column order

# "rank",
# "zi",
# "zi_type",
# "zi_alternative",
# "zi_variant",
# "tone",
# "pinyin",
# "radical",
# "decomposition",
# "translation",
# "etymology_type",
# "etymology_semantic",
# "etymology_phonetic",
# "etymology_hint",
# "matches",
# "strokes",
# "medians",
# "radStrokes",

FIELDS = [
    "zi",
]

DIR_OUTPUT = "/mnt/data/Temp/csv-src"
FILE_OUTPUT = os.path.join(DIR_OUTPUT, f"{RANGE}.csv")

match = re.fullmatch(r"\s*(\d+)\s*-\s*(\d+)\s*", RANGE)
if not match:
    raise SystemExit(f"Invalid RANGE '{RANGE}'. Expected a string like '1-500'.")

first, last = int(match.group(1)), int(match.group(2))
if first > last:
    raise SystemExit(f"Invalid RANGE '{RANGE}': the first number is greater than the last.")

conn = sqlite3.connect(FILE_DATABASE)
cursor = conn.cursor()

# SQLite reads an unknown "name" as a plain string, so check the column names first
columns = {row[1].lower() for row in cursor.execute(f'PRAGMA table_info("{TABLE}")')}
missing = [f for f in FIELDS if f.lower() not in columns]
if missing:
    raise SystemExit(f'Columns not found in table "{TABLE}": {", ".join(missing)}')

column_list = ", ".join(f'"{f}"' for f in FIELDS)

cursor.execute(
    f'SELECT {column_list} FROM "{TABLE}" WHERE "rank" BETWEEN ? AND ? ORDER BY "rank"',
    (first, last),
)

os.makedirs(DIR_OUTPUT, exist_ok=True)

written = 0

with open(FILE_OUTPUT, "w", encoding="utf-8", newline="") as f:
    # QUOTE_NONNUMERIC: every string is in double quotes, numbers are not
    writer = csv.writer(f, quoting=csv.QUOTE_NONNUMERIC, lineterminator="\n")

    for row in cursor:
        writer.writerow(["" if value is None else value for value in row])  # NULL -> ""
        written += 1

conn.close()

print(f"Rows written: {written}")
print(f"File: {FILE_OUTPUT}")
