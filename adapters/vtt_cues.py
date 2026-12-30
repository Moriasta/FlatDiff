"""Compare WebVTT caption tracks ignoring header comments and blank blocks."""

from __future__ import annotations

import re

EXTENSIONS = (".vtt",)

_BLOCK_SPLIT_RE = re.compile(r"\r?\n\s*\r?\n")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    cleaned = text.lstrip("\ufeff").strip()
    if not cleaned.startswith("WEBVTT"):
        raise ValueError("WebVTT input must start with WEBVTT header")
    out: dict[str, object] = {}
    cue_idx = 0
    for block in _BLOCK_SPLIT_RE.split(cleaned)[1:]:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines or lines[0].startswith(("NOTE", "STYLE")):
            continue
        cue_idx += 1
        if "-->" in lines[0]:
            label = str(cue_idx)
            timing = lines[0]
            body = "\n".join(lines[1:])
        else:
            label = lines[0]
            timing = lines[1] if len(lines) > 1 else ""
            body = "\n".join(lines[2:])
        anchor = timing if key == "time" else label
        out[f"vtt[{anchor}].time"] = timing
        out[f"vtt[{anchor}].text"] = body
    return out


CASES = [
    (
        "WEBVTT\n\nNOTE draft\n\nintro\n00:01.000 --> 00:03.000\nWelcome\n",
        "WEBVTT - clean\n\nintro\n00:01.000 --> 00:03.000\nWelcome\n",
        [],
    ),
    (
        "WEBVTT\n\n00:01.000 --> 00:03.000\nWelcome\n",
        "WEBVTT\n\n00:01.000 --> 00:03.000\nWelcome back\n",
        [("~", "vtt[1].text")],
    ),
]
