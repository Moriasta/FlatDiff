"""Compare single-row SQL INSERT statements independent of column ordering."""

from __future__ import annotations

import ast
import re

EXTENSIONS = (".sql",)

_INSERT_RE = re.compile(
    r"(?i)^\s*INSERT\s+INTO\s+([A-Za-z0-9_`\"\.]+)\s*\(([^)]+)\)\s*VALUES\s*\((.+)\)\s*;?\s*$"
)


def _split_sql_values(expr: str) -> list[object]:
    # Convert SQL single-quoted escaped '' and NULL into Python tuple literal safely
    tokens: list[object] = []
    cur: list[str] = []
    in_str = False
    i = 0
    while i < len(expr):
        ch = expr[i]
        if in_str:
            if ch == "'" and i + 1 < len(expr) and expr[i + 1] == "'":
                cur.append("'")
                i += 2
                continue
            if ch == "'":
                in_str = False
                tokens.append("".join(cur))
                cur = []
                # advance to comma
                while i + 1 < len(expr) and expr[i + 1] != ",":
                    i += 1
            else:
                cur.append(ch)
        else:
            if ch == "'":
                in_str = True
                cur = []
            elif ch == ",":
                raw_tok = "".join(cur).strip()
                if raw_tok:
                    tokens.append(_parse_scalar(raw_tok))
                cur = []
            else:
                cur.append(ch)
        i += 1
    tail = "".join(cur).strip()
    if tail:
        tokens.append(_parse_scalar(tail))
    return tokens


def _parse_scalar(tok: str) -> object:
    if tok.upper() == "NULL":
        return None
    if tok.upper() in {"TRUE", "FALSE"}:
        return tok.upper() == "TRUE"
    try:
        return ast.literal_eval(tok)
    except Exception:
        return tok


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    row_idx = 0
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("--"):
            continue
        m = _INSERT_RE.match(stripped)
        if not m:
            raise ValueError(f"Unsupported SQL statement: {raw}")
        table = m.group(1).strip('`"')
        cols = [c.strip().strip('`"') for c in m.group(2).split(",")]
        vals = _split_sql_values(m.group(3))
        if len(cols) != len(vals):
            raise ValueError(f"Column/value count mismatch in: {raw}")
        rec = dict(zip(cols, vals))
        row_idx += 1
        anchor = f"{key}={rec[key]}" if (key and key in rec) else str(row_idx)
        for col in sorted(rec):
            out[f"{table}[{anchor}].{col}"] = rec[col]
    return out


CASES = [
    (
        "-- seed\nINSERT INTO users (id, name, active) VALUES (1, 'Alice', TRUE);\n",
        "INSERT INTO users (active, id, name) VALUES (true, 1, 'Alice');\n",
        [],
        "id",
    ),
    (
        "INSERT INTO users (id, role) VALUES (1, 'member');\n",
        "INSERT INTO users (id, role) VALUES (1, 'admin');\n",
        [("~", "users[id=1].role")],
        "id",
    ),
]
