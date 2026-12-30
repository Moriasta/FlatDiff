"""Extract Markdown YAML-subset frontmatter and heading outline structure."""

from __future__ import annotations

import re

EXTENSIONS = (".md", ".markdown")

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    lines = text.splitlines()
    out: dict[str, object] = {}
    idx = 0
    if lines and lines[0].strip() == "---":
        idx = 1
        while idx < len(lines) and lines[idx].strip() != "---":
            fm_line = lines[idx].strip()
            if fm_line and not fm_line.startswith("#") and ":" in fm_line:
                fk, fv = fm_line.split(":", 1)
                out[f"meta.{fk.strip()}"] = fv.strip().strip("'\"")
            idx += 1
        idx += 1

    in_fence = False
    h_count = 0
    for line in lines[idx:]:
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = _HEADING_RE.match(line)
        if m:
            h_count += 1
            out[f"heading[{h_count}]"] = f"H{len(m.group(1))}:{m.group(2)}"
    return out


CASES = [
    (
        "---\ntitle: \"Guide\"\ndraft: false\n---\n\n# Intro\n\n```sh\n# not heading\n```\n",
        "---\ndraft: false\ntitle: Guide\n---\n# Intro\n",
        [],
    ),
    (
        "---\ntitle: Old\n---\n# Intro\n",
        "---\ntitle: New\n---\n# Intro\n## Usage\n",
        [("+", "heading[2]"), ("~", "meta.title")],
    ),
]
