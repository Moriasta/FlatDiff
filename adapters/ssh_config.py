"""Flatten OpenSSH client Host blocks and case-insensitive directives."""

from __future__ import annotations

import re

EXTENSIONS = ("ssh_config", ".sshconfig")

_KV_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9]*)\s*(?:=|\s)\s*(.+?)\s*$")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    current_hosts = ["*"]
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = _KV_RE.match(stripped)
        if not m:
            raise ValueError(f"Malformed SSH config line: {raw}")
        directive = m.group(1).lower()
        val = m.group(2).strip().strip('"')
        if directive == "host":
            current_hosts = sorted(val.split())
            continue
        for h in current_hosts:
            out[f"host[{h}].{directive}"] = val
    return out


CASES = [
    (
        "Host bastion\n  HostName 10.0.0.2\n  User ops\n  Port 2222\n",
        "Host bastion\n  port 2222\n  user ops\n  hostname 10.0.0.2\n",
        [],
    ),
    (
        "Host web\n  Port 22\n",
        "Host web\n  Port 2200\n  ForwardAgent no\n",
        [("+", "host[web].forwardagent"), ("~", "host[web].port")],
    ),
]
