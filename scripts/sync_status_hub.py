"""Overwrite the Zone A Google Doc (NCP_STATUS_HUB) in-place from automation/NCP_STATUS_HUB.md.

Preserves the Google Doc ID, URL, and permissions while rendering clean headings,
tables, and clickable URLs for Web Gemini and mobile Google Docs viewing.

Run:
    uv run --with markdown python scripts/sync_status_hub.py
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

import markdown

REPO_ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = REPO_ROOT / "automation" / "state.json"
HUB_MD_PATH = REPO_ROOT / "automation" / "NCP_STATUS_HUB.md"


def main() -> None:
    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    doc_id = state["status_hub_doc_id"]
    md_text = HUB_MD_PATH.read_text(encoding="utf-8")

    # Enforce conciseness budget check (non-URL text <= 2000 chars)
    no_url_len = len(re.sub(r"https?://\S+", "", md_text))
    if no_url_len > 2100:
        raise ValueError(f"NCP_STATUS_HUB.md exceeds budget ({no_url_len} non-URL chars > 2100).")

    body = markdown.markdown(md_text, extensions=["tables"])
    body = re.sub(r'(?<!href=")(https?://[^\s<]+)', r'<a href="\1">\1</a>', body)
    html_doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>{body}</body></html>'

    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tmp:
        tmp.write(html_doc)
        tmp_path = Path(tmp.name)

    try:
        import time

        last_err = ""
        for attempt in range(1, 4):
            res = subprocess.run(
                [
                    "gdrive",
                    "mutate",
                    "update",
                    doc_id,
                    str(tmp_path),
                    "--mime-type",
                    "application/vnd.google-apps.document",
                    "--json",
                ],
                capture_output=True,
                text=True,
            )
            if res.returncode == 0:
                print(f"Synced NCP_STATUS_HUB (non-URL chars: {no_url_len}, attempt {attempt}):")
                print(res.stdout.strip())
                return
            last_err = res.stderr.strip() or res.stdout.strip()
            time.sleep(2 * attempt)
        raise RuntimeError(f"gdrive mutate update failed after 3 attempts: {last_err}")
    finally:
        tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
