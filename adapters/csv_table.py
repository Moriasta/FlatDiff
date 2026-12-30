"""Align CSV rows by primary key column or row number regardless of column order."""

from __future__ import annotations

import csv
import io

EXTENSIONS = (".csv",)


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        return {}
    if key and key not in reader.fieldnames:
        raise ValueError(f"Key column '{key}' not found in CSV header")
    out: dict[str, object] = {}
    for idx, row in enumerate(reader, 1):
        row_id = f"{key}={row[key]}" if key else str(idx)
        for col in sorted(reader.fieldnames):
            out[f"row[{row_id}].{col}"] = row.get(col, "")
    return out


CASES = [
    (
        "id,name,role\n2,Bob,dev\n1,Alice,admin\n",
        "role,id,name\nadmin,1,Alice\ndev,2,Bob\n",
        [],
        "id",
    ),
    (
        "id,score\n1,90\n2,85\n",
        "id,score\n1,95\n3,88\n",
        [
            ("+", "row[id=3].id"),
            ("+", "row[id=3].score"),
            ("-", "row[id=2].id"),
            ("-", "row[id=2].score"),
            ("~", "row[id=1].score"),
        ],
        "id",
    ),
]
