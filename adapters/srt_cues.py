"""Compare SRT subtitle cues by cue number or timestamp interval."""

from __future__ import annotations

import re

EXTENSIONS = (".srt",)

_BLOCK_SPLIT_RE = re.compile(r"\r?\n\s*\r?\n")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    cleaned = text.lstrip("\ufeff").strip()
    if not cleaned:
        return {}
    out: dict[str, object] = {}
    for idx, block in enumerate(_BLOCK_SPLIT_RE.split(cleaned), 1):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        if "-->" in lines[0]:
            cue_id = str(idx)
            timing = lines[0]
            caption = "\n".join(lines[1:])
        else:
            cue_id = lines[0]
            timing = lines[1]
            caption = "\n".join(lines[2:])
        anchor = timing if key == "time" else cue_id
        out[f"cue[{anchor}].time"] = timing
        out[f"cue[{anchor}].text"] = caption
    return out


CASES = [
    (
        "1\r\n00:00:01,000 --> 00:00:02,500\r\nHello world\r\n",
        "\ufeff1\n00:00:01,000 --> 00:00:02,500\nHello world\n",
        [],
    ),
    (
        "1\n00:00:01,000 --> 00:00:02,500\nHello\n",
        "1\n00:00:01,200 --> 00:00:02,700\nHello!\n",
        [("~", "cue[1].text"), ("~", "cue[1].time")],
    ),
]
