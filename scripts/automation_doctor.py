"""Boot briefing, Memory Cleaner, and Truth-vs-Tracker preflight doctor for NCP-GENL automations.

Inspired by Botiverse Raft's `raft-computer doctor`, `system.cleaner` (MEMORY.md budget),
and `recipes/work/generate-trackers` (fail-closed truth-vs-tracker parity):
  - `--boot`: Prints a compact startup briefing (identity pointer, auth status, Memory Cleaner
    usage, Truth-vs-Tracker parity, last 3 runs from RUN_LEDGER.jsonl, pending EXTRA_TASKS.md,
    and Waiting-on-Human drafts).
  - `--preflight`: Runs strict deterministic checks before creating an `auto/ncp-*` PR
    (scripts compile, JSON validity, MEMORY.md <= 6 KiB, NCP_STATUS_HUB.md <= 2,000 non-URL
    chars, state.json <-> NCP_STATUS_HUB.md parity, lessons/ == docs/lessons/, and blocking
    Human-Commit-only paths like `.github/workflows/`).

Run:
    uv run --offline python scripts/automation_doctor.py --boot
    uv run --offline python scripts/automation_doctor.py --preflight
"""

from __future__ import annotations

import argparse
import json
import py_compile
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MEMORY_PATH = REPO_ROOT / "automation" / "MEMORY.md"
STATE_PATH = REPO_ROOT / "automation" / "state.json"
HUB_PATH = REPO_ROOT / "automation" / "NCP_STATUS_HUB.md"
EXTRA_PATH = REPO_ROOT / "automation" / "EXTRA_TASKS.md"
LEDGER_PATH = REPO_ROOT / "automation" / "RUN_LEDGER.jsonl"

MEMORY_MAX_BYTES = 6144  # 6 KiB Cleaner hard budget
MEMORY_WARN_BYTES = 4915  # 80% advisory warning
HUB_MAX_NON_URL_CHARS = 2000
HUMAN_COMMIT_ONLY_PREFIXES = (".github/workflows/",)


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)


def parse_md_section(text: str, heading: str) -> list[str]:
    """Extract bullet lines under a `## <heading>` section."""
    m = re.search(rf"^##\s+{re.escape(heading)}\s*$([\s\S]*?)(?=^##\s+|\Z)", text, re.MULTILINE)
    if not m:
        return []
    lines: list[str] = []
    for raw in m.group(1).splitlines():
        s = raw.strip()
        if not s or s == "---" or s.lower() in ("_none_", "none"):
            continue
        if s.startswith("- "):
            lines.append(s[2:].strip())
    return lines


def check_memory_cleaner() -> dict[str, object]:
    if not MEMORY_PATH.exists():
        return {"ok": False, "bytes": 0, "max_bytes": MEMORY_MAX_BYTES, "warning": "automation/MEMORY.md missing"}
    size = MEMORY_PATH.stat().st_size
    text = MEMORY_PATH.read_text(encoding="utf-8")
    required_headings = ("## 1.", "## 2.", "## 3.")
    missing = [h for h in required_headings if h not in text]
    warn = None
    if size > MEMORY_MAX_BYTES:
        warn = f"MEMORY.md exceeds {MEMORY_MAX_BYTES}B Cleaner hard budget ({size}B); trim/archive stale entries!"
    elif size > MEMORY_WARN_BYTES:
        warn = f"MEMORY.md is at {size}/{MEMORY_MAX_BYTES}B (>=80%); consider archiving completed details soon."
    if missing:
        warn = f"MEMORY.md missing required sections: {missing}"
    return {
        "ok": size <= MEMORY_MAX_BYTES and not missing,
        "bytes": size,
        "max_bytes": MEMORY_MAX_BYTES,
        "warning": warn,
    }


def check_truth_parity() -> dict[str, object]:
    errors: list[str] = []
    warnings: list[str] = []

    # 1. Scripts compile
    for py_file in sorted((REPO_ROOT / "scripts").glob("*.py")):
        try:
            py_compile.compile(str(py_file), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"Syntax error in {py_file.name}: {exc}")

    # 2. state.json valid JSON
    state: dict = {}
    try:
        state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        errors.append(f"Invalid automation/state.json: {exc}")

    # 3. NCP_STATUS_HUB.md budget & parity with state.json
    hub_text = HUB_PATH.read_text(encoding="utf-8") if HUB_PATH.exists() else ""
    no_url = len(re.sub(r"https?://\S+", "", hub_text))
    if no_url > HUB_MAX_NON_URL_CHARS:
        errors.append(f"NCP_STATUS_HUB.md has {no_url} non-URL chars (> {HUB_MAX_NON_URL_CHARS}).")
    elif no_url < 1500:
        warnings.append(f"NCP_STATUS_HUB.md is concise ({no_url} < 1500 target floor).")

    if state and hub_text:
        cur_ch = str(state.get("current_chapter", ""))
        last_cmd = str(state.get("last_processed_cmd_id", ""))
        if cur_ch and cur_ch not in hub_text:
            errors.append(f"Parity drift: state.json current_chapter={cur_ch!r} missing from NCP_STATUS_HUB.md.")
        if last_cmd and last_cmd not in hub_text:
            errors.append(f"Parity drift: state.json last_processed_cmd_id={last_cmd!r} missing from NCP_STATUS_HUB.md.")
        for sec in ("## METADATA", "## TODAY_LINKS", "## FLASHCARDS_TODAY", "## ACTIVE_QUIZ", "## INBOX_ACK", "## ANSWER_KEY"):
            if sec not in hub_text:
                errors.append(f"Missing required section {sec!r} in NCP_STATUS_HUB.md.")

    # 4. lessons/ == docs/lessons/
    lessons_dir = REPO_ROOT / "lessons"
    docs_lessons_dir = REPO_ROOT / "docs" / "lessons"
    if lessons_dir.exists():
        for src in sorted(lessons_dir.glob("*.html")):
            dst = docs_lessons_dir / src.name
            if not dst.exists() or src.read_bytes() != dst.read_bytes():
                errors.append(
                    f"Lesson sync drift: {src.relative_to(REPO_ROOT)} != {dst.relative_to(REPO_ROOT)} "
                    "(run `uv run --offline python scripts/build_site.py`)."
                )

    # 5. Human-Commit-only boundary guard (changed files)
    diff_proc = run_cmd(["git", "status", "--porcelain"])
    blocked_paths: list[str] = []
    for line in diff_proc.stdout.splitlines():
        path_part = line[3:].strip().split(" -> ")[-1]
        if any(path_part.startswith(p) for p in HUMAN_COMMIT_ONLY_PREFIXES):
            blocked_paths.append(path_part)
    if blocked_paths:
        errors.append(
            f"Human-Commit boundary violation: cannot push {blocked_paths} via auto/ncp-* PR "
            "(draft in automation/EXTRA_TASKS.md 'Waiting on Human' instead)."
        )

    return {"ok": not errors, "hub_non_url_chars": no_url, "errors": errors, "warnings": warnings}


def check_auth() -> dict[str, bool]:
    out: dict[str, bool] = {}
    for tool in ("gmail", "gdrive", "gh"):
        p = run_cmd([tool, "auth", "status"])
        out[tool] = p.returncode == 0
    return out


def read_recent_ledger(n: int = 3) -> list[dict]:
    if not LEDGER_PATH.exists():
        return []
    rows = [line.strip() for line in LEDGER_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    parsed: list[dict] = []
    for r in rows[-n:]:
        try:
            parsed.append(json.loads(r))
        except json.JSONDecodeError:
            continue
    return parsed


def read_extra_tasks() -> dict[str, list[str]]:
    if not EXTRA_PATH.exists():
        return {"pending": [], "waiting_on_human": []}
    txt = EXTRA_PATH.read_text(encoding="utf-8")
    return {
        "pending": parse_md_section(txt, "Pending"),
        "waiting_on_human": parse_md_section(txt, "Waiting on Human (Agent-Draft + Human-Commit)"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="NCP-GENL automation boot briefing & preflight doctor.")
    parser.add_argument("--boot", action="store_true", help="Print startup briefing (auth, memory, ledger, extra tasks).")
    parser.add_argument("--preflight", action="store_true", help="Run strict fail-closed preflight checks.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON.")
    args = parser.parse_args()

    if not args.boot and not args.preflight:
        args.boot = True

    memory = check_memory_cleaner()
    parity = check_truth_parity()
    report: dict[str, object] = {
        "memory_cleaner": memory,
        "truth_parity": parity,
    }

    if args.boot:
        branch = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
        head_sha = run_cmd(["git", "rev-parse", "--short", "HEAD"]).stdout.strip()
        state = json.loads(STATE_PATH.read_text(encoding="utf-8")) if STATE_PATH.exists() else {}
        report["git"] = {"branch": branch, "head": head_sha}
        report["auth"] = check_auth()
        report["state_summary"] = {
            "current_chapter": state.get("current_chapter"),
            "current_chapter_passed": state.get("current_chapter_passed"),
            "next_chapter": state.get("next_chapter"),
            "last_processed_cmd_id": state.get("last_processed_cmd_id"),
            "processed_count": len(state.get("processed_cmd_ids", [])),
        }
        report["recent_runs"] = read_recent_ledger(3)
        report["extra_tasks"] = read_extra_tasks()

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        if args.boot:
            git_info = report["git"]
            st = report["state_summary"]
            print(f"=== NCP AUTOMATION BOOT BRIEFING ({git_info['branch']} @ {git_info['head']}) ===")
            print(f"Auth: {report['auth']}")
            print(
                f"Study State: ch={st['current_chapter']} passed={st['current_chapter_passed']} "
                f"next={st['next_chapter']} last_cmd={st['last_processed_cmd_id']} (processed={st['processed_count']})"
            )
            print(
                f"Memory Cleaner: {memory['bytes']}/{memory['max_bytes']} B "
                f"({'OK' if memory['ok'] else 'OVER BUDGET'})"
                + (f" — {memory['warning']}" if memory["warning"] else "")
            )
            print(
                f"Truth Parity: {'PASS' if parity['ok'] else 'FAIL'} "
                f"(hub={parity['hub_non_url_chars']} non-URL chars)"
            )
            for err in parity["errors"]:
                print(f"  [ERROR] {err}")
            extras = report["extra_tasks"]
            print(f"Extra Tasks Pending ({len(extras['pending'])}):")
            for item in extras["pending"]:
                print(f"  - {item}")
            if extras["waiting_on_human"]:
                print(f"Waiting on Human ({len(extras['waiting_on_human'])}):")
                for item in extras["waiting_on_human"]:
                    print(f"  - {item}")
            print("Recent Runs (RUN_LEDGER.jsonl):")
            for r in report["recent_runs"]:
                print(f"  - [{r.get('ts_cst')}] PR#{r.get('pr')} {r.get('sha')} {r.get('status')} :: {r.get('summary')}")
        else:
            if memory["ok"] and parity["ok"]:
                print(
                    f"[Doctor Preflight PASS] MEMORY.md={memory['bytes']}/{memory['max_bytes']}B, "
                    f"hub={parity['hub_non_url_chars']} non-URL chars, scripts/state/lessons/boundaries OK"
                )
                if memory["warning"]:
                    print(f"[Doctor WARN] {memory['warning']}")
            else:
                if memory["warning"]:
                    print(f"[Doctor FAIL] {memory['warning']}", file=sys.stderr)
                for err in parity["errors"]:
                    print(f"[Doctor FAIL] {err}", file=sys.stderr)

    if args.preflight and (not memory["ok"] or not parity["ok"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
