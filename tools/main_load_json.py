#!/usr/bin/env python

import json
import os
import sqlite3

# TEST WITH NEW CONSTANTS!

DIRECTORY = "/mnt/data/Development/zones/linguistics/zh-resources/strokes"
DATABASE = "/home/lux/.scripts/apps/hanzi-russificator/database/hanzi-15.sqlite"
TABLE = "hanzi"

REQUIRED_KEYS = ("strokes", "medians")   # radStrokes is optional


def to_text(value):
    """Store lists as compact JSON text, keeping the Chinese characters unescaped."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


conn = sqlite3.connect(DATABASE)
cursor = conn.cursor()

file_count = 0
updated_count = 0
without_radstrokes = 0
no_row = []
errors = []

sql = f'UPDATE "{TABLE}" SET "strokes" = ?, "medians" = ?, "radStrokes" = ? WHERE "zi" = ?'

for name in sorted(os.listdir(DIRECTORY)):
    path = os.path.join(DIRECTORY, name)

    if not (os.path.isfile(path) and name.endswith(".json")):
        continue

    file_count += 1
    zi = os.path.splitext(name)[0]

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        errors.append((zi, f"cannot read file ({e})"))
        continue

    if not isinstance(data, dict):
        errors.append((zi, "top-level value is not an object"))
        continue

    missing = [key for key in REQUIRED_KEYS if key not in data]
    if missing:
        errors.append((zi, f"missing keys {missing}"))
        continue

    if not isinstance(data["strokes"], list) or not isinstance(data["medians"], list):
        errors.append((zi, "strokes and medians must be lists"))
        continue

    if len(data["strokes"]) != len(data["medians"]):
        errors.append((zi, f"strokes={len(data['strokes'])} but medians={len(data['medians'])}"))
        continue

    # radStrokes: optional; NULL in the database when the file doesn't have it
    if "radStrokes" in data:
        if not isinstance(data["radStrokes"], list):
            errors.append((zi, "radStrokes is not a list"))
            continue
        rad_value = to_text(data["radStrokes"])
    else:
        rad_value = None
        without_radstrokes += 1

    cursor.execute(
        sql,
        (
            to_text(data["strokes"]),
            to_text(data["medians"]),
            rad_value,
            zi,
        ),
    )

    if cursor.rowcount == 0:
        no_row.append(zi)
    else:
        updated_count += 1

conn.commit()

cursor.execute(f'SELECT COUNT(*) FROM "{TABLE}" WHERE "strokes" IS NULL')
no_strokes = cursor.fetchone()[0]
cursor.execute(f'SELECT COUNT(*) FROM "{TABLE}" WHERE "radStrokes" IS NULL')
no_radstrokes = cursor.fetchone()[0]

conn.close()

print(f"JSON files: {file_count}")
print(f"Rows updated: {updated_count}")
print(f"Files without radStrokes: {without_radstrokes}")
print(f"Rows without strokes in the table: {no_strokes}")
print(f"Rows without radStrokes in the table: {no_radstrokes}")

if no_row:
    print(f"\nNo matching row in the table ({len(no_row)}):")
    for zi in no_row:
        print(f"  {zi}")

if errors:
    print(f"\nFiles skipped ({len(errors)}):")
    for zi, message in errors:
        print(f"  {zi}: {message}")


# JSON files: 9574
# Rows updated: 9574
# Files without radStrokes: 556
# Rows without strokes in the table: 0
# Rows without radStrokes in the table: 556
