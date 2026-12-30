"""Compare crontab schedules and environment assignments."""

from __future__ import annotations

import re

EXTENSIONS = (".cron", "crontab")

_ENV_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    out: dict[str, object] = {}
    job_idx = 0
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@"):
            parts = line.split(None, 1)
            if len(parts) < 2:
                raise ValueError(f"Malformed @shortcut cron line: {raw}")
            sched, cmd = parts[0], parts[1].strip()
        else:
            m_env = _ENV_RE.match(line)
            if m_env:
                out[f"env.{m_env.group(1)}"] = m_env.group(2).strip().strip("'\"")
                continue
            parts = line.split(None, 5)
            if len(parts) < 6:
                raise ValueError(f"Malformed 5-field cron line: {raw}")
            sched = " ".join(parts[:5])
            cmd = parts[5].strip()
        job_idx += 1
        anchor = cmd if key == "cmd" else str(job_idx)
        out[f"job[{anchor}].schedule"] = sched
        out[f"job[{anchor}].command"] = cmd
    return out


CASES = [
    (
        "# nightly\nTZ=Asia/Taipei\n0 3 * * * /usr/local/bin/backup.sh\n",
        "TZ=\"Asia/Taipei\"\n\n0  3  *  *  *   /usr/local/bin/backup.sh\n",
        [],
    ),
    (
        "0 3 * * * /bin/sync.sh\n",
        "30 4 * * * /bin/sync.sh\n",
        [("~", "job[/bin/sync.sh].schedule")],
        "cmd",
    ),
]
