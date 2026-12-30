"""Flatten INI configuration sections while preserving option key casing."""

from __future__ import annotations

import configparser

EXTENSIONS = (".ini", ".cfg", ".conf")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str  # type: ignore[assignment]
    try:
        parser.read_string(text)
    except configparser.Error as exc:
        raise ValueError(f"Invalid INI content: {exc}") from exc
    out: dict[str, object] = {}
    for opt, val in parser.defaults().items():
        out[f"[DEFAULT].{opt}"] = val
    for section in parser.sections():
        for opt, val in parser.items(section, raw=True):
            if opt in parser.defaults() and parser.defaults()[opt] == val:
                continue
            out[f"[{section}].{opt}"] = val
    return out


CASES = [
    (
        "[db]\nhost = 127.0.0.1\nport = 5432\n[cache]\nenabled = true\n",
        "[cache]\nenabled = true\n[db]\nport = 5432\nhost = 127.0.0.1\n",
        [],
    ),
    (
        "[db]\nport = 5432\n",
        "[db]\nport = 5433\npool = 10\n",
        [("+", "[db].pool"), ("~", "[db].port")],
    ),
]
