"""Parse .env assignments handling export prefixes, quotes and comments."""

from __future__ import annotations

import re

EXTENSIONS = (".env", ".env.local", ".env.example", ".env.production")

_LINE_RE = re.compile(
    r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$"
)


def _strip_value(raw: str) -> str:
    if raw.startswith(("'", '"')):
        q = raw[0]
        end_idx = raw.find(q, 1)
        if end_idx != -1:
            return raw[1:end_idx]
    if " #" in raw:
        raw = raw.split(" #", 1)[0].rstrip()
    return raw


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = _LINE_RE.match(line)
        if not match:
            raise ValueError(f"Invalid dotenv assignment: {line}")
        out[match.group(1)] = _strip_value(match.group(2))
    return out


CASES = [
    (
        "# comment\nPORT=8080\nexport APP_ENV=\"prod\"\n",
        "APP_ENV='prod' # inline\nPORT=8080\n",
        [],
    ),
    (
        "PORT=8080\nOLD_KEY=1\n",
        "PORT=9000\nNEW_KEY=2\n",
        [("+", "NEW_KEY"), ("-", "OLD_KEY"), ("~", "PORT")],
    ),
]
