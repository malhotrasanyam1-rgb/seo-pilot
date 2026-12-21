"""Used by the algorithm-watch GitHub Action: find Google ranking updates missing from the updates log."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from .feedback import parse_status_incidents

LOG = Path(__file__).resolve().parents[2] / "skills" / "seo-expert" / "references" / "google-updates.md"


def known_updates(log_text: str) -> set[str]:
    return {m.strip() for m in re.findall(r"^\|\s*\d{4}-\d{2}-\d{2}\s*\|[^|]*\|\s*([^|]+?)\s*\|\s*$", log_text, re.M)}


def main(argv: list[str]) -> int:
    incidents = json.loads(Path(argv[0]).read_text())
    new = parse_status_incidents(incidents, known_updates(LOG.read_text()))
    print(json.dumps(new, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
