"""Parse .editorconfig preamble and glob sections into normalized settings."""

from __future__ import annotations

EXTENSIONS = (".editorconfig",)


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    section = "$preamble"
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith(("#", ";")):
            continue
        if stripped.startswith("[") and stripped.endswith("]"):
            section = stripped[1:-1].strip()
            continue
        if "=" not in stripped:
            raise ValueError(f"Malformed EditorConfig line: {raw}")
        k, v = stripped.split("=", 1)
        out[f"[{section}].{k.strip().lower()}"] = v.strip().lower()
    return out


CASES = [
    (
        "root = true\n\n[*.py]\nindent_style = space\nindent_size = 4\n",
        "ROOT=TRUE\n[*.py]\nINDENT_SIZE=4\nindent_style=space\n",
        [],
    ),
    (
        "[*.js]\nindent_size = 2\n",
        "[*.js]\nindent_size = 4\nend_of_line = lf\n",
        [("+", "[*.js].end_of_line"), ("~", "[*.js].indent_size")],
    ),
]
