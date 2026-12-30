"""Infer column types and nullability of CSV files without comparing cell PII."""

from __future__ import annotations

import csv
import io

EXTENSIONS = (".schema.csv",)


def _classify_cell(val: str) -> str:
    s = val.strip()
    if s == "":
        return "empty"
    if s.lower() in {"true", "false"}:
        return "bool"
    try:
        int(s)
        return "int"
    except ValueError:
        pass
    try:
        float(s)
        return "float"
    except ValueError:
        return "str"


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        return {}
    types_seen: dict[str, set[str]] = {c: set() for c in reader.fieldnames}
    nullable: dict[str, bool] = {c: False for c in reader.fieldnames}
    for row in reader:
        for col in reader.fieldnames:
            kind = _classify_cell(row.get(col, "") or "")
            if kind == "empty":
                nullable[col] = True
            else:
                types_seen[col].add(kind)
    out: dict[str, object] = {}
    for col in sorted(reader.fieldnames):
        tset = types_seen[col]
        if not tset:
            inferred = "empty"
        elif tset <= {"int", "float"} and "float" in tset:
            inferred = "float"
        elif len(tset) == 1:
            inferred = next(iter(tset))
        else:
            inferred = "mixed"
        out[f"col[{col}].type"] = inferred
        out[f"col[{col}].nullable"] = nullable[col]
    return out


CASES = [
    (
        "id,email,active\n1,a@x.io,true\n2,b@y.io,false\n",
        "active,id,email\ntrue,99,other@z.org\n",
        [],
    ),
    (
        "id,amount\n1,100\n2,200\n",
        "id,amount\n1,100.5\n2,\n",
        [("~", "col[amount].nullable"), ("~", "col[amount].type")],
    ),
]
