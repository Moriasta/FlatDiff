"""Map hostnames to target IP addresses from /etc/hosts formatted files."""

from __future__ import annotations

EXTENSIONS = ("hosts", ".hosts")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) < 2:
            raise ValueError(f"Malformed hosts entry: {raw}")
        ip_addr = parts[0].lower()
        for host in parts[1:]:
            out[f"host.{host.lower()}"] = ip_addr
    return out


CASES = [
    (
        "# local\n127.0.0.1 localhost app.local\n10.0.0.5 db.local\n",
        "10.0.0.5 DB.LOCAL\n127.0.0.1 app.local\n127.0.0.1 localhost\n",
        [],
    ),
    (
        "10.0.0.5 db.local\n",
        "10.0.0.9 db.local api.local\n",
        [("+", "host.api.local"), ("~", "host.db.local")],
    ),
]
