"""Compare tab-separated tables by key column or row index."""

from __future__ import annotations

import csv
import io

EXTENSIONS = (".tsv", ".tab")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    reader = csv.DictReader(io.StringIO(text), delimiter="\t")
    if not reader.fieldnames:
        return {}
    if key and key not in reader.fieldnames:
        raise ValueError(f"Key column '{key}' not found in TSV header")
    out: dict[str, object] = {}
    for idx, row in enumerate(reader, 1):
        row_id = f"{key}={row[key]}" if key else str(idx)
        for col in sorted(reader.fieldnames):
            out[f"row[{row_id}].{col}"] = row.get(col, "")
    return out


CASES = [
    (
        "code\tprice\nA1\t100\nB2\t200\n",
        "price\tcode\n200\tB2\n100\tA1\n",
        [],
        "code",
    ),
    (
        "code\tprice\nA1\t100\n",
        "code\tprice\nA1\t120\n",
        [("~", "row[code=A1].price")],
        "code",
    ),
]
