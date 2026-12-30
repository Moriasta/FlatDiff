"""Parse systemd unit files preserving repeated directives per section."""

from __future__ import annotations

EXTENSIONS = (".service", ".timer", ".socket")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    grouped: dict[str, list[str]] = {}
    section = "Unit"
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            continue
        if "=" not in line:
            raise ValueError(f"Malformed systemd directive: {raw}")
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip()
        # Empty assignment resets prior list in systemd
        full_key = f"[{section}].{k}"
        if v == "":
            grouped[full_key] = []
        else:
            grouped.setdefault(full_key, []).append(v)
    out: dict[str, object] = {}
    for fk in sorted(grouped):
        vals = grouped[fk]
        if len(vals) == 1:
            out[fk] = vals[0]
        else:
            for i, item in enumerate(vals):
                out[f"{fk}[{i}]"] = item
    return out


CASES = [
    (
        "[Service]\nUser=app\nRestart=on-failure\n[Unit]\nDescription=Demo\n",
        "[Unit]\nDescription=Demo\n[Service]\nRestart=on-failure\nUser=app\n",
        [],
    ),
    (
        "[Service]\nRestart=no\n",
        "[Service]\nRestart=always\nRestartSec=5\n",
        [("+", "[Service].RestartSec"), ("~", "[Service].Restart")],
    ),
]
