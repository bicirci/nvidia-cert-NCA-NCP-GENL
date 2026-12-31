"""Fetch unprocessed [NCP-CMD] Gmail messages reliably (NEVER filtering by is:unread).

Reliability & Raft-inspired delivery safeguards:
- Self-sent emails (From == To) and viewed emails are already marked READ in Gmail,
  so NEVER filter by `is:unread`; deduplicate strictly via `automation/state.json`'s
  `processed_cmd_ids` (at-least-once delivery idempotency).
- Computes `age_hours` and `delivered_late` (> 24h) from RFC 2822 Date header so late
  commands are checked for freshness before acting (inspired by Raft `inbox.md`).
- Sorts `pending` chronologically oldest-first so multi-command batches execute in order.

Run:
    uv run --offline python scripts/fetch_ncp_cmds.py
"""

from __future__ import annotations

import email.utils
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = REPO_ROOT / "automation" / "state.json"
LATE_THRESHOLD_HOURS = 24.0


def fetch_messages(query: str = 'in:anywhere subject:"NCP-CMD" newer_than:30d', max_results: int = 20) -> str:
    res = subprocess.run(
        ["gmail", "readonly", "read", query, "--max", str(max_results)],
        capture_output=True,
        text=True,
        check=True,
    )
    return res.stdout


def _parse_age(date_str: str, now_utc: datetime) -> tuple[float, float | None, bool]:
    if not date_str:
        return 0.0, None, False
    try:
        dt = email.utils.parsedate_to_datetime(date_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        dt_utc = dt.astimezone(timezone.utc)
        age_h = round(max(0.0, (now_utc - dt_utc).total_seconds() / 3600.0), 2)
        return dt_utc.timestamp(), age_h, age_h > LATE_THRESHOLD_HOURS
    except Exception:  # noqa: BLE001
        return 0.0, None, False


def parse_messages(raw: str) -> list[dict[str, object]]:
    chunks = re.split(r"\n--- Message \d+ ---\n", raw)
    now_utc = datetime.now(timezone.utc)
    msgs: list[dict[str, object]] = []
    seen_in_batch: set[str] = set()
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
        cmd_id = cmd_m.group(1)
        if cmd_id in seen_in_batch:
            continue
        seen_in_batch.add(cmd_id)
        ts, age_h, late = _parse_age(date, now_utc)
        msgs.append(
            {
                "cmd_id": cmd_id,
                "subject": subject,
                "date": date,
                "age_hours": age_h,
                "delivered_late": late,
                "_sort_ts": ts,
                "body": body,
            }
        )
    msgs.sort(key=lambda m: (m["_sort_ts"], str(m["cmd_id"])))
    for m in msgs:
        m.pop("_sort_ts", None)
    return msgs


def main() -> None:
    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    processed = set(state.get("processed_cmd_ids", []))
    raw = fetch_messages()
    msgs = parse_messages(raw)
    pending = [m for m in msgs if m["cmd_id"] not in processed]
    print(
        json.dumps(
            {
                "total_found": len(msgs),
                "pending_count": len(pending),
                "late_pending_count": sum(1 for m in pending if m.get("delivered_late")),
                "pending": pending,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
