"""Parse .netrc machine and default stanzas across single or multi-line layouts."""

from __future__ import annotations

import shlex

EXTENSIONS = (".netrc", "_netrc")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    tokens = shlex.split(text, comments=True)
    out: dict[str, object] = {}
    current = "default"
    i = 0
    while i < len(tokens):
        tok = tokens[i].lower()
        if tok == "default":
            current = "default"
            i += 1
        elif tok == "machine" and i + 1 < len(tokens):
            current = tokens[i + 1].lower()
            i += 2
        elif tok in {"login", "password", "account", "port"} and i + 1 < len(tokens):
            out[f"machine[{current}].{tok}"] = tokens[i + 1]
            i += 2
        else:
            raise ValueError(f"Unexpected .netrc token: {tokens[i]}")
    return out


CASES = [
    (
        "machine api.example.com login deploy password token_a\n",
        "# multi-line\nmachine API.EXAMPLE.COM\n  password token_a\n  login deploy\n",
        [],
    ),
    (
        "machine git.local login ci password old_pw\n",
        "machine git.local login ci password new_pw\n",
        [("~", "machine[git.local].password")],
    ),
]
