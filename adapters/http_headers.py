"""Normalize HTTP header blocks case-insensitively while preserving multi-values."""

from __future__ import annotations

EXTENSIONS = (".headers", ".http")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    grouped: dict[str, list[str]] = {}
    out: dict[str, object] = {}
    for idx, raw in enumerate(text.splitlines()):
        line = raw.strip()
        if not line:
            break
        if idx == 0 and (line.startswith("HTTP/") or line.split(" ", 1)[0] in {"GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"}):
            out["$start_line"] = " ".join(line.split())
            continue
        if ":" not in line:
            raise ValueError(f"Malformed HTTP header line: {raw}")
        hname, hval = line.split(":", 1)
        grouped.setdefault(hname.strip().lower(), []).append(hval.strip())
    for hname in sorted(grouped):
        vals = sorted(grouped[hname])
        for i, v in enumerate(vals):
            out[f"header.{hname}[{i}]"] = v
    return out


CASES = [
    (
        "HTTP/1.1 200 OK\nContent-Type: application/json\nX-Cache: HIT\n",
        "HTTP/1.1 200 OK\nx-cache: HIT\ncontent-type: application/json\n",
        [],
    ),
    (
        "Cache-Control: no-store\n",
        "cache-control: max-age=60\nX-Frame-Options: DENY\n",
        [("+", "header.x-frame-options[0]"), ("~", "header.cache-control[0]")],
    ),
]
