"""Compare Dockerfile stage base images, EXPOSE ports and ENV declarations."""

from __future__ import annotations

import shlex

EXTENSIONS = ("dockerfile", ".dockerfile")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    stage = "stage0"
    stage_idx = 0
    ports: set[str] = set()
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) < 2:
            continue
        instr, rest = parts[0].upper(), parts[1].strip()
        if instr == "FROM":
            tokens = rest.split()
            image = tokens[0]
            if len(tokens) >= 3 and tokens[-2].upper() == "AS":
                stage = tokens[-1]
            else:
                stage = f"stage{stage_idx}"
            stage_idx += 1
            out[f"stage[{stage}].from"] = image
        elif instr == "WORKDIR":
            out[f"stage[{stage}].workdir"] = rest
        elif instr == "EXPOSE":
            for p in rest.split():
                ports.add(p)
        elif instr == "ENV":
            if "=" in rest:
                for tok in shlex.split(rest):
                    if "=" in tok:
                        ek, ev = tok.split("=", 1)
                        out[f"stage[{stage}].env.{ek}"] = ev
            else:
                kv = rest.split(None, 1)
                if len(kv) == 2:
                    out[f"stage[{stage}].env.{kv[0]}"] = kv[1]
    if ports:
        out["expose.ports"] = sorted(ports)
    return out


CASES = [
    (
        "FROM python:3.12-slim AS app\nENV PYTHONDONTWRITEBYTECODE=1 PORT=8000\nEXPOSE 8000 9090\n",
        "# app image\nFROM python:3.12-slim as app\nEXPOSE 9090\nEXPOSE 8000\nENV PORT=8000\nENV PYTHONDONTWRITEBYTECODE=1\n",
        [],
    ),
    (
        "FROM python:3.11-slim AS app\nWORKDIR /srv\n",
        "FROM python:3.12-slim AS app\nWORKDIR /app\n",
        [("~", "stage[app].from"), ("~", "stage[app].workdir")],
    ),
]
