#!/usr/bin/env python

import gzip
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

# Which rows to dump when there are no command-line arguments:
#   ""          all rows
#   "18"        one rank
#   "18,25,300" these ranks
#   "100-103"   an inclusive range of ranks
# A command-line argument, if given, overrides this value.
RANKS = "3-5"

DATABASE = "../data/zi-database/hanzi.sqlite"
TABLE = "hanzi"

DIRECTORY = "/mnt/data/Temp/files"
# DIRECTORY = "../data/zi-attributes"

SCRIPT_DIR = Path(__file__).resolve().parent
DB_PATH = (SCRIPT_DIR / DATABASE).resolve()

# Fields to export, in output order (these are also the key names in the JSON files)
EXPORT_FIELDS = [
    "rank",
    "zi",
    "zi_type",
    "zi_alternative",
    "zi_variant",
    "tone",
    "pinyin",
    "radical",
    "decomposition",
    "translation",
    "etymology_type",
    "etymology_semantic",
    "etymology_phonetic",
    "etymology_hint",
    "matches",
    "strokes",
    "medians",
    "radStrokes",
]

# Always stored as JSON text: parse into real lists, report anything that fails
JSON_COLUMNS = {"matches", "strokes", "medians", "radstrokes"}

USAGE = (
    "Usage: main_dump_json.py [RANK | RANK,RANK,... | FIRST-LAST]\n"
    "  RANK         a single rank, e.g. 18\n"
    "  RANK,RANK    several ranks separated by commas, no spaces, e.g. 18,25,300\n"
    "  FIRST-LAST   an inclusive range of ranks, e.g. 100-103\n"
    "  (no argument) the RANKS constant in the script; all rows if it is empty"
)


def parse_selection(args, source):
    """Return (ranks, rank_range) for a list holding the selection string.

    ranks       - list of ints for a single number or a comma list, else None
    rank_range  - (first, last) for 'first-last', else None
    Both are None when the list is empty (all rows).
    source      - where the selection came from, used in error messages."""
    if not args:
        return None, None

    if len(args) > 1:
        raise SystemExit(
            "Too many arguments. Write the ranks without spaces, e.g. 18,25,300\n" + USAGE
        )

    arg = args[0]

    if re.fullmatch(r"\d+", arg):
        return [int(arg)], None

    if re.fullmatch(r"\d+(,\d+)+", arg):
        return [int(n) for n in arg.split(",")], None

    match = re.fullmatch(r"(\d+)-(\d+)", arg)
    if match:
        first, last = int(match.group(1)), int(match.group(2))
        if first > last:
            raise SystemExit(
                f"Invalid range '{arg}' ({source}): the first number is greater than the last."
            )
        return None, (first, last)

    raise SystemExit(f"Cannot understand '{arg}' ({source}).\n" + USAGE)


# The command line wins; without arguments the RANKS constant is used.
# Whitespace in RANKS is ignored, so "1, 3" and 18 (a number) work there too.
if sys.argv[1:]:
    selection, source = sys.argv[1:], "command line"
else:
    ranks_text = re.sub(r"\s+", "", str(RANKS))
    selection, source = ([ranks_text] if ranks_text else []), "RANKS constant"

ranks, rank_range = parse_selection(selection, source)

if ranks is not None:
    print(f"Selection ({source}): ranks {','.join(str(n) for n in sorted(set(ranks)))}")
elif rank_range is not None:
    print(f"Selection ({source}): ranks {rank_range[0]}-{rank_range[1]}")
else:
    print(f"Selection ({source}): all rows")

if ranks is not None:
    # The numbers were validated as integers above, so they are safe to put in the SQL text
    id_list = ",".join(str(n) for n in sorted(set(ranks)))
    query, params = f'SELECT * FROM "{TABLE}" WHERE "rank" IN ({id_list}) ORDER BY "rank"', ()
elif rank_range is not None:
    query, params = f'SELECT * FROM "{TABLE}" WHERE "rank" BETWEEN ? AND ? ORDER BY "rank"', rank_range
else:
    query, params = f'SELECT * FROM "{TABLE}" ORDER BY "rank"', ()

conn = sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)
cursor = conn.cursor()

cursor.execute(query, params)
columns = [d[0] for d in cursor.description]
columns_lower = [c.lower() for c in columns]

missing = [f for f in EXPORT_FIELDS if f.lower() not in columns_lower]
if missing:
    raise SystemExit(f'Columns not found in table "{TABLE}": {", ".join(missing)}')

os.makedirs(DIRECTORY, exist_ok=True)

written = 0
found_ranks = set()
skipped = []
problems = []

for row in cursor:
    record = {c.lower(): v for c, v in zip(columns, row)}
    zi = record["zi"]
    found_ranks.add(record["rank"])

    if not zi or "/" in zi or "\\" in zi:
        skipped.append(repr(zi))
        continue

    data = {}
    for field in EXPORT_FIELDS:
        value = record[field.lower()]
        if value is None:
            continue  # missing field: leave the key out

        key_lower = field.lower()

        if key_lower in JSON_COLUMNS:
            try:
                value = json.loads(value)
            except (TypeError, json.JSONDecodeError) as e:
                problems.append((zi, field, str(e)))
                continue

        data[field] = value

    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))

    path = os.path.join(DIRECTORY, f"{zi}.json.gz")
    with open(path, "wb") as raw:
        # Same as gzip -9 -n: maximum compression, no file name or timestamp in the header
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw,
                           compresslevel=9, mtime=0) as gz:
            gz.write(text.encode("utf-8"))

    written += 1

conn.close()

print(f"Files written: {written}")

if ranks is not None:
    not_found = sorted(set(ranks) - found_ranks)
    if not_found:
        print(f"\nNo row with this rank in the table ({len(not_found)}):")
        for rank in not_found:
            print(f"  {rank}")

if skipped:
    print(f"\nRows skipped, no usable zi ({len(skipped)}):")
    for item in skipped:
        print(f"  {item}")

if problems:
    print(f"\nColumns that are not valid JSON ({len(problems)}):")
    for zi, column, message in problems:
        print(f"  {zi} / {column}: {message}")
