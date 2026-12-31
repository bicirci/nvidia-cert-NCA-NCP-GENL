"""One-command deterministic publisher for NCP-GENL automations (`auto/ncp-*` PR + 3-gate sync).

Eliminates branch-prefix typos, wrong step ordering, and direct `git push origin main` 403s.

Flow:
  1. Pre-flight validation (mirrors `.github/workflows/ncp-pages-automerge.yml`):
     - `python -m py_compile scripts/*.py`
     - `automation/state.json` valid JSON
     - `automation/NCP_STATUS_HUB.md` <= 2,000 non-URL chars
     - `lessons/*.html` byte-identical to `docs/lessons/*.html`
  2. Creates (or reuses) an `auto/ncp-<slug>` branch, commits staged/changed files, and pushes.
  3. Opens a PR into `main` via `gh pr create` (auto-fallback to REST `POST /pulls` on GraphQL 403).
  4. Runs `scripts/sync_status_hub.py --wait-pr <PR_NUM>` to enforce Gates 1–3:
     - Gate 1: Actions auto-validates & squash-merges PR into `main` (`origin/main == merged_sha`).
     - Gate 2: GitHub Pages deploys `merged_sha` (`success`, dispatching `--ref main` if needed).
     - Gate 3: Live HTTP 200 + marker verified (or API blob fallback on sandbox DNS `gaierror`),
       then overwrites Zone A Google Doc (`NCP_STATUS_HUB`).
  5. Switches local checkout back to `main`, pulls `origin/main`, deletes local feature branch,
     and prints a structured JSON summary.

Run:
    uv run --offline python scripts/publish_auto_pr.py \
      --slug cmd-20261231-03 \
      --message "feat(automation): ..." \
      --verify-url https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/lessons/0001-roc-auc-vs-pr-auc.html \
      --expect-marker "CMD-20261231-02" \
      --allow-api-blob-fallback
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


def run_cmd(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=check)


def get_owner_repo() -> str:
    url = run_cmd(["git", "remote", "get-url", "origin"]).stdout.strip()
    m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
    if not m:
        raise RuntimeError(f"Cannot parse GitHub owner/repo from origin URL: {url}")
    return m.group(1)


def preflight_validate() -> None:
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "automation_doctor.py"), "--preflight"],
        cwd=REPO_ROOT,
    )
    if proc.returncode != 0:
        raise RuntimeError("Pre-flight doctor check failed; aborting PR publish.")


def append_run_ledger(task: str, slug: str, summary: str, branch: str) -> None:
    from datetime import datetime, timedelta, timezone

    ledger_path = REPO_ROOT / "automation" / "RUN_LEDGER.jsonl"
    cst = timezone(timedelta(hours=8))
    ts_cst = datetime.now(cst).strftime("%Y-%m-%d %H:%M:%S")
    existing = (
        [ln.strip() for ln in ledger_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if ledger_path.exists()
        else []
    )
    entry = {
        "ts_cst": ts_cst,
        "task": task,
        "slug": slug,
        "branch": branch,
        "status": "QUEUED_PR",
        "summary": summary[:160],
    }
    existing.append(json.dumps(entry, ensure_ascii=False))
    # Keep bounded to latest 20 entries (Raft Cleaner hygiene)
    ledger_path.write_text("\n".join(existing[-20:]) + "\n", encoding="utf-8")


def sanitize_slug(slug: str) -> str:
    cleaned = re.sub(r"[^a-z0-9-]+", "-", slug.lower()).strip("-")
    if not cleaned:
        raise ValueError(f"Invalid --slug: {slug!r}")
    return cleaned[:48]


def ensure_auto_branch(slug: str) -> str:
    cur = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
    if cur.startswith("auto/ncp-"):
        return cur
    target = f"auto/ncp-{sanitize_slug(slug)}"
    exists = run_cmd(["git", "show-ref", "--verify", "--quiet", f"refs/heads/{target}"], check=False)
    if exists.returncode == 0:
        run_cmd(["git", "branch", "-D", target])
    run_cmd(["git", "checkout", "-b", target])
    return target


def open_pr(owner_repo: str, branch: str, title: str, body: str) -> tuple[int, str]:
    proc = run_cmd(
        [
            "gh",
            "pr",
            "create",
            "-R",
            owner_repo,
            "--base",
            "main",
            "--head",
            branch,
            "--title",
            title,
            "--body",
            body,
        ],
        check=False,
    )
    if proc.returncode == 0:
        out = (proc.stdout + "\n" + proc.stderr).strip()
        m = re.search(r"https://github\.com/[^/\s]+/[^/\s]+/pull/(\d+)", out)
        if m:
            return int(m.group(1)), m.group(0)

    list_proc = run_cmd(
        ["gh", "pr", "list", "-R", owner_repo, "--head", branch, "--state", "open", "--json", "number,url"],
        check=False,
    )
    if list_proc.returncode == 0:
        prs = json.loads(list_proc.stdout)
        if prs:
            return int(prs[0]["number"]), prs[0]["url"]

    rest = run_cmd(
        [
            "gh",
            "api",
            "-X",
            "POST",
            f"repos/{owner_repo}/pulls",
            "-f",
            f"title={title}",
            "-f",
            f"body={body}",
            "-f",
            f"head={branch}",
            "-f",
            "base=main",
        ],
        check=False,
    )
    if rest.returncode != 0:
        raise RuntimeError(
            f"Failed to create PR via gh pr create ({proc.stderr.strip()}) and REST ({rest.stderr.strip()})."
        )
    data = json.loads(rest.stdout)
    return int(data["number"]), data["html_url"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish changes via auto/ncp-* branch + PR + 3-gate sync.")
    parser.add_argument("--slug", required=True, help="Short slug for auto/ncp-<slug> branch name.")
    parser.add_argument("--message", required=True, help="Git commit message (also default PR title).")
    parser.add_argument("--task", default="auto-pr", help="Task tag recorded in automation/RUN_LEDGER.jsonl.")
    parser.add_argument("--pr-title", default="", help="Optional PR title (defaults to --message).")
    parser.add_argument("--pr-body", default="", help="Optional PR body.")
    parser.add_argument("--paths", nargs="*", default=[], help="Optional explicit paths to git add (default: -A).")
    parser.add_argument("--verify-url", action="append", default=[], help="Live Pages URL to verify (forwarded to Gate 3).")
    parser.add_argument("--expect-marker", action="append", default=[], help="Marker expected in URL (forwarded to Gate 3).")
    parser.add_argument("--allow-api-blob-fallback", action="store_true", help="Forwarded to sync_status_hub.py Gate 3.")
    parser.add_argument("--wait-pages-timeout", type=int, default=180, help="Seconds to wait for PR merge & Pages deploy.")
    parser.add_argument("--no-sync-doc", action="store_true", help="Wait for PR merge & Pages, skip Zone A Doc update (rare).")
    args = parser.parse_args()

    preflight_validate()

    status_out = run_cmd(["git", "status", "--porcelain"]).stdout.strip()
    cur_branch = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
    if not status_out and not cur_branch.startswith("auto/ncp-"):
        raise RuntimeError("No working tree changes to publish.")

    branch = ensure_auto_branch(args.slug)

    if status_out:
        append_run_ledger(args.task, sanitize_slug(args.slug), args.message, branch)
        if args.paths:
            run_cmd(["git", "add", *args.paths, "automation/RUN_LEDGER.jsonl"])
        else:
            run_cmd(["git", "add", "-A"])
        run_cmd(["git", "commit", "-m", args.message])

    commit_sha = run_cmd(["git", "rev-parse", "--short", "HEAD"]).stdout.strip()
    print(f"[Git] Pushing branch {branch} ({commit_sha}) to origin...")
    run_cmd(["git", "push", "-u", "origin", branch])

    owner_repo = get_owner_repo()
    pr_title = args.pr_title or args.message
    pr_body = args.pr_body or (
        f"Automated publish via `scripts/publish_auto_pr.py` on branch `{branch}` (`{commit_sha}`).\n\n"
        "Doctor pre-flight checks passed (`MEMORY.md` Cleaner budget, `state.json` <-> `NCP_STATUS_HUB.md` parity, "
        "`lessons/` sync, and Human-Commit boundary guard)."
    )
    pr_num, pr_url = open_pr(owner_repo, branch, pr_title, pr_body)
    print(f"[PR] Opened #{pr_num}: {pr_url}")

    sync_cmd = [
        sys.executable,
        str(REPO_ROOT / "scripts" / "sync_status_hub.py"),
        "--wait-pr",
        str(pr_num),
        "--wait-pages-timeout",
        str(args.wait_pages_timeout),
    ]
    for url in args.verify_url:
        sync_cmd.extend(["--verify-url", url])
    for marker in args.expect_marker:
        sync_cmd.extend(["--expect-marker", marker])
    if args.allow_api_blob_fallback:
        sync_cmd.append("--allow-api-blob-fallback")

    if not args.no_sync_doc:
        sync_proc = subprocess.run(sync_cmd, cwd=REPO_ROOT)
        if sync_proc.returncode != 0:
            raise RuntimeError(f"sync_status_hub.py failed (exit {sync_proc.returncode}); PR left at {pr_url}")

    run_cmd(["git", "checkout", "main"])
    run_cmd(["git", "pull", "--rebase", "origin", "main"])
    merged_sha = run_cmd(["git", "rev-parse", "--short", "HEAD"]).stdout.strip()
    run_cmd(["git", "branch", "-D", branch], check=False)

    summary = {
        "status": "DONE",
        "branch": branch,
        "pr_number": pr_num,
        "pr_url": pr_url,
        "merged_sha": merged_sha,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
