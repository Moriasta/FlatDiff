"""Compare Git .gitattributes path patterns and normalized attribute tokens."""

from __future__ import annotations

EXTENSIONS = (".gitattributes",)


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split()
        pattern = parts[0]
        for token in parts[1:]:
            if "=" in token:
                k, v = token.split("=", 1)
                out[f"pattern[{pattern}].{k}"] = v
            elif token.startswith("-"):
                out[f"pattern[{pattern}].{token[1:]}"] = False
            elif token.startswith("!"):
                out[f"pattern[{pattern}].{token[1:]}"] = "unspecified"
            else:
                out[f"pattern[{pattern}].{token}"] = True
    return out


CASES = [
    (
        "* text=auto eol=lf\n*.png -text -diff\n",
        "*.png -diff -text\n* eol=lf text=auto\n",
        [],
    ),
    (
        "*.sh text eol=lf\n",
        "*.sh text eol=crlf\n",
        [("~", "pattern[*.sh].eol")],
    ),
]
