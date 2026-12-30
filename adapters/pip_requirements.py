"""Compare Python requirements lists using PEP 503 normalized package names."""

from __future__ import annotations

import re

EXTENSIONS = ("requirements.txt", ".reqs")

_REQ_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*(?:\[[A-Za-z0-9,._-]+\])?)\s*(.*)$")


def _norm_pkg(name: str) -> str:
    if "[" in name:
        base, extras = name.split("[", 1)
        ext_sorted = ",".join(sorted(e.strip().lower() for e in extras.rstrip("]").split(",") if e.strip()))
        return f"{re.sub(r'[-_.]+', '-', base).lower()}[{ext_sorted}]"
    return re.sub(r"[-_.]+", "-", name).lower()


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        m = _REQ_RE.match(line)
        if not m:
            raise ValueError(f"Unrecognized requirement specifier: {raw}")
        pkg = _norm_pkg(m.group(1))
        spec = "".join(m.group(2).split()) or "*"
        out[f"pkg.{pkg}"] = spec
    return out


CASES = [
    (
        "# core deps\nFastAPI[all] >= 0.110.0\npydantic_settings==2.2.1\n",
        "pydantic-settings == 2.2.1\nfastapi[all]>=0.110.0\n",
        [],
    ),
    (
        "requests==2.31.0\nurllib3<2.0\n",
        "requests==2.32.3\nhttpx>=0.27\n",
        [("+", "pkg.httpx"), ("-", "pkg.urllib3"), ("~", "pkg.requests")],
    ),
]
