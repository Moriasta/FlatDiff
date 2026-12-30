"""Flatten nested JSON documents into canonical JSONPath-style scalar maps."""

from __future__ import annotations

import json

EXTENSIONS = (".json",)


def _walk(node: object, prefix: str, out: dict[str, object], key: str | None) -> None:
    if isinstance(node, dict):
        if not node:
            out[prefix] = {}
            return
        for k in sorted(node.keys()):
            segment = f"{prefix}.{k}" if not k.isidentifier() else f"{prefix}.{k}"
            if "." in k or " " in k:
                segment = f'{prefix}["{k}"]'
            _walk(node[k], segment, out, key)
    elif isinstance(node, list):
        if not node:
            out[prefix] = []
            return
        if key and all(isinstance(item, dict) and key in item for item in node):
            for item in node:
                assert isinstance(item, dict)
                pk = str(item[key])
                _walk(item, f"{prefix}[{key}={pk}]", out, key)
        else:
            for idx, item in enumerate(node):
                _walk(item, f"{prefix}[{idx}]", out, key)
    else:
        out[prefix] = node


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc
    out: dict[str, object] = {}
    _walk(parsed, "$", out, key)
    return out


CASES = [
    (
        '{"b": 2, "a": {"x": true, "y": "ok"}}',
        '{"a": {"y": "ok", "x": true}, "b": 2}',
        [],
    ),
    (
        '{"port": 8080, "debug": false, "old_flag": 1}',
        '{"port": 9090, "debug": false, "new_flag": 2}',
        [("+", "$.new_flag"), ("-", "$.old_flag"), ("~", "$.port")],
    ),
]
