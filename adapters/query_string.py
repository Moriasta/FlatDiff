"""Compare URLs or query strings ignoring parameter ordering."""

from __future__ import annotations

from urllib.parse import parse_qs, urlsplit

EXTENSIONS = (".qs", ".query")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    raw = text.strip()
    if not raw:
        return {}
    out: dict[str, object] = {}
    if "://" in raw or raw.startswith("/"):
        parts = urlsplit(raw)
        if parts.scheme:
            out["$url.scheme"] = parts.scheme.lower()
        if parts.netloc:
            out["$url.host"] = parts.netloc.lower()
        if parts.path:
            out["$url.path"] = parts.path
        query = parts.query
    else:
        query = raw.lstrip("?")
    params = parse_qs(query, keep_blank_values=True)
    for k in sorted(params):
        vals = sorted(params[k])
        for idx, v in enumerate(vals):
            out[f"param.{k}[{idx}]"] = v
    return out


CASES = [
    (
        "https://api.example.com/search?tag=py&page=1&tag=cli",
        "https://API.EXAMPLE.COM/search?tag=cli&tag=py&page=1",
        [],
    ),
    (
        "page=1&limit=20",
        "page=2&limit=20&sort=asc",
        [("+", "param.sort[0]"), ("~", "param.page[0]")],
    ),
]
