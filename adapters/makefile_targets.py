"""Extract Makefile target dependencies and variable assignments."""

from __future__ import annotations

import re

EXTENSIONS = ("makefile", ".mk", "gnumakefile")

_VAR_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*([:?+]?=)\s*(.*)$")
_TARGET_RE = re.compile(r"^([A-Za-z0-9_./-]+)\s*:\s*([^=].*|)$")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    for raw in text.splitlines():
        if raw.startswith("\t") or not raw.strip() or raw.lstrip().startswith("#"):
            continue
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        mv = _VAR_RE.match(line)
        if mv:
            out[f"var.{mv.group(1)}"] = f"{mv.group(2)} {mv.group(3).strip()}".strip()
            continue
        mt = _TARGET_RE.match(line)
        if mt and not mt.group(1).startswith("."):
            deps = sorted(mt.group(2).split())
            out[f"target[{mt.group(1)}].deps"] = deps
    return out


CASES = [
    (
        "# build\nCC := gcc\nall: build test\n\t@echo done\n",
        "all: test build\nCC := gcc\n",
        [],
    ),
    (
        "build: main.c\n",
        "build: main.c util.c\nclean:\n",
        [("+", "target[clean].deps"), ("~", "target[build].deps")],
    ),
]
