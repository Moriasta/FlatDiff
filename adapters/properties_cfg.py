"""Parse Java .properties files supporting =/: separators and line continuations."""

from __future__ import annotations

import re

EXTENSIONS = (".properties",)

_SEP_RE = re.compile(r"^\s*([^=:\s]+)\s*(?:[=:]|\s)\s*(.*)$")


def _join_logical_lines(text: str) -> list[str]:
    logical: list[str] = []
    buf = ""
    continuing = False
    for raw in text.splitlines():
        line = raw.lstrip() if continuing else raw
        stripped = line.strip()
        if not continuing and (not stripped or stripped.startswith(("#", "!"))):
            continue
        # Odd number of trailing backslashes indicates continuation
        bs_count = len(line) - len(line.rstrip("\\"))
        if bs_count % 2 == 1:
            buf += line[:-1]
            continuing = True
        else:
            buf += line
            logical.append(buf)
            buf = ""
            continuing = False
    if buf:
        logical.append(buf)
    return logical


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    for entry in _join_logical_lines(text):
        m = _SEP_RE.match(entry)
        if m:
            out[m.group(1)] = m.group(2).strip()
        else:
            out[entry.strip()] = ""
    return out


CASES = [
    (
        "# app settings\napp.port = 8080\napp.title: Demo \\\nService\n",
        "! comment\napp.title=Demo Service\napp.port:8080\n",
        [],
    ),
    (
        "db.pool=10\n",
        "db.pool=20\ndb.ssl=true\n",
        [("+", "db.ssl"), ("~", "db.pool")],
    ),
]
