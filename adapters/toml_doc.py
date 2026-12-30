"""Flatten TOML configuration files using standard library tomllib."""

from __future__ import annotations

import datetime
import tomllib

from adapters.json_doc import _walk

EXTENSIONS = (".toml",)


def _normalize(obj: object) -> object:
    if isinstance(obj, dict):
        return {k: _normalize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_normalize(v) for v in obj]
    if isinstance(obj, (datetime.datetime, datetime.date, datetime.time)):
        return obj.isoformat()
    return obj


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    try:
        parsed = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"Invalid TOML: {exc}") from exc
    out: dict[str, object] = {}
    _walk(_normalize(parsed), "$", out, key)
    return out


CASES = [
    (
        '[package]\nname = "demo"\nversion = "0.1.0"\n',
        'package = { version = "0.1.0", name = "demo" }\n',
        [],
    ),
    (
        '[server]\nport = 8000\n',
        '[server]\nport = 8080\nworkers = 4\n',
        [("+", "$.server.workers"), ("~", "$.server.port")],
    ),
]
