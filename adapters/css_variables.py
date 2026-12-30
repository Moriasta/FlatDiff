"""Extract CSS custom property (--var) declarations grouped by selector."""

from __future__ import annotations

import re

EXTENSIONS = (".css",)

_COMMENT_RE = re.compile(r"/\*[\s\S]*?\*/")
_BLOCK_RE = re.compile(r"([^{}]+)\{([^{}]*)\}")
_VAR_RE = re.compile(r"(--[A-Za-z0-9_-]+)\s*:\s*([^;]+)")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    stripped = _COMMENT_RE.sub("", text)
    out: dict[str, object] = {}
    for bmatch in _BLOCK_RE.finditer(stripped):
        selector = " ".join(bmatch.group(1).split())
        body = bmatch.group(2)
        for vmatch in _VAR_RE.finditer(body):
            vname = vmatch.group(1).strip()
            vval = " ".join(vmatch.group(2).split())
            out[f"{selector}::{vname}"] = vval
    return out


CASES = [
    (
        "/* theme */\n:root { --bg: #fff; --fg: #111; color: var(--fg); }\n",
        ":root {\n  --fg: #111;\n  --bg: #fff;\n}\n",
        [],
    ),
    (
        ":root { --bg: #fff; }\n",
        ":root { --bg: #000; --accent: #09f; }\n",
        [("+", ":root::--accent"), ("~", ":root::--bg")],
    ),
]
