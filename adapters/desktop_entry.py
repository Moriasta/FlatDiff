"""Compare freedesktop .desktop entries normalizing semicolon list fields."""

from __future__ import annotations

EXTENSIONS = (".desktop",)

_LIST_KEYS = {"Categories", "MimeType", "Keywords", "OnlyShowIn", "NotShowIn"}


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    group = "Desktop Entry"
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            group = line[1:-1].strip()
            continue
        if "=" not in line:
            raise ValueError(f"Malformed desktop entry line: {raw}")
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip()
        if k in _LIST_KEYS:
            items = sorted(item for item in (p.strip() for p in v.split(";")) if item)
            out[f"[{group}].{k}"] = items
        else:
            out[f"[{group}].{k}"] = v
    return out


CASES = [
    (
        "[Desktop Entry]\nType=Application\nName=Viewer\nCategories=Utility;TextTools;\n",
        "[Desktop Entry]\nCategories=TextTools;Utility\nName=Viewer\nType=Application\n",
        [],
    ),
    (
        "[Desktop Entry]\nName=Viewer\nTerminal=false\n",
        "[Desktop Entry]\nName=Viewer\nTerminal=true\n",
        [("~", "[Desktop Entry].Terminal")],
    ),
]
