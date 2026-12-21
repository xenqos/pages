import json
import os
import sqlite3
from pathlib import Path

DIRECTORY = "/mnt/data/Temp/json"
DATABASE = "./hanzi-15.sqlite"
TABLE = "hanzi"

SCRIPT_DIR = Path(__file__).resolve().parent
DB_PATH = (SCRIPT_DIR / DATABASE).resolve()

# Always stored as JSON text: parse into real lists, report anything that fails
JSON_COLUMNS = {"matches", "strokes", "medians", "radstrokes"}

# Stored as JSON text only if the value looks like a list; otherwise kept as a plain string
OPTIONAL_JSON_COLUMNS = {"pinyin"}

# Column name (lowercase) -> key name in the JSON file
RENAME = {"radstrokes": "radStrokes"}

conn = sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)
cursor = conn.cursor()

cursor.execute(f'SELECT * FROM "{TABLE}"')
columns = [d[0] for d in cursor.description]

if "zi" not in [c.lower() for c in columns]:
    raise SystemExit(f'Column "zi" not found in table "{TABLE}".')

os.makedirs(DIRECTORY, exist_ok=True)

written = 0
skipped = []
problems = []

for row in cursor:
    record = dict(zip(columns, row))
    zi = record.get("zi")

    if not zi or "/" in zi or "\\" in zi:
        skipped.append(repr(zi))
        continue

    data = {}
    for column, value in record.items():
        if value is None:
            continue  # missing field: leave the key out

        key_lower = column.lower()
        key = RENAME.get(key_lower, column)

        if key_lower in JSON_COLUMNS:
            try:
                value = json.loads(value)
            except (TypeError, json.JSONDecodeError) as e:
                problems.append((zi, column, str(e)))
                continue
        elif key_lower in OPTIONAL_JSON_COLUMNS and isinstance(value, str) \
                and value.lstrip().startswith("["):
            try:
                value = json.loads(value)
            except json.JSONDecodeError as e:
                problems.append((zi, column, str(e)))
                continue

        data[key] = value

    path = os.path.join(DIRECTORY, f"{zi}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    written += 1

conn.close()

print(f"Files written: {written}")

if skipped:
    print(f"\nRows skipped, no usable zi ({len(skipped)}):")
    for item in skipped:
        print(f"  {item}")

if problems:
    print(f"\nColumns that are not valid JSON ({len(problems)}):")
    for zi, column, message in problems:
        print(f"  {zi} / {column}: {message}")
