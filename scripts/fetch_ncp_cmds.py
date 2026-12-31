"""Fetch unprocessed [NCP-CMD] Gmail messages reliably (NEVER filtering by is:unread).

Why:
- Self-sent emails (From == To) and emails opened in Gmail/Web Gemini are marked READ.
- Filtering by `is:unread` misses those commands!
- Idempotency is guaranteed strictly via `automation/state.json`'s `processed_cmd_ids`.

Run:
    uv run python scripts/fetch_ncp_cmds.py
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = REPO_ROOT / "automation" / "state.json"


def fetch_messages(query: str = 'in:anywhere subject:"NCP-CMD" newer_than:30d', max_results: int = 20) -> str:
    res = subprocess.run(
        ["gmail", "readonly", "read", query, "--max", str(max_results)],
        capture_output=True,
        text=True,
        check=True,
    )
    return res.stdout


def parse_messages(raw: str) -> list[dict[str, str]]:
    chunks = re.split(r"\n--- Message \d+ ---\n", raw)
    msgs: list[dict[str, str]] = []
    for chunk in chunks[1:]:
        parts = chunk.split("\n---\n", 1)
        header = parts[0] if parts else ""
        body = parts[1].strip() if len(parts) > 1 else ""
        subj_m = re.search(r"^Subject:\s*(.+)$", header, re.MULTILINE)
        date_m = re.search(r"^Date:\s*(.+)$", header, re.MULTILINE)
        subject = subj_m.group(1).strip() if subj_m else ""
        date = date_m.group(1).strip() if date_m else ""
        cmd_m = re.search(r"(CMD-[A-Za-z0-9_-]+)", f"{subject}\n{body}")
        if not cmd_m:
            continue
        msgs.append(
            {
                "cmd_id": cmd_m.group(1),
                "subject": subject,
                "date": date,
                "body": body,
            }
        )
    return msgs


def main() -> None:
    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    processed = set(state.get("processed_cmd_ids", []))
    raw = fetch_messages()
    msgs = parse_messages(raw)
    pending = [m for m in msgs if m["cmd_id"] not in processed]
    print(json.dumps({"total_found": len(msgs), "pending_count": len(pending), "pending": pending}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
