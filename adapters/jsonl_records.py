"""Compare JSON Lines streams aligned by key field or record index."""

from __future__ import annotations

import json

from adapters.json_doc import _walk

EXTENSIONS = (".jsonl", ".ndjson")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    idx = 0
    for line_no, raw in enumerate(text.splitlines(), 1):
        stripped = raw.strip()
        if not stripped:
            continue
        idx += 1
        try:
            obj = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSONL at line {line_no}: {exc}") from exc
        if key and isinstance(obj, dict) and key in obj:
            prefix = f"record[{key}={obj[key]}]"
        else:
            prefix = f"record[{idx}]"
        _walk(obj, prefix, out, key=None)
    return out


CASES = [
    (
        '{"id": "u2", "tier": "pro"}\n{"id": "u1", "tier": "free"}\n',
        '{"tier": "free", "id": "u1"}\n{"tier": "pro", "id": "u2"}\n',
        [],
        "id",
    ),
    (
        '{"id": "u1", "tier": "free"}\n',
        '{"id": "u1", "tier": "pro"}\n',
        [("~", "record[id=u1].tier")],
        "id",
    ),
]
