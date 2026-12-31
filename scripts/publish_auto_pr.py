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


def preflight_validate() -> int:
    # 1. Compile-check all scripts
    for py_file in sorted((REPO_ROOT / "scripts").glob("*.py")):
        py_compile.compile(str(py_file), doraise=True)

    # 2. Validate state.json
    json.loads((REPO_ROOT / "automation" / "state.json").read_text(encoding="utf-8"))

    # 3. Validate NCP_STATUS_HUB.md non-URL budget
    hub_text = (REPO_ROOT / "automation" / "NCP_STATUS_HUB.md").read_text(encoding="utf-8")
    no_url = len(re.sub(r"https?://\S+", "", hub_text))
    if no_url > 2000:
        raise RuntimeError(f"Pre-flight FAILED: automation/NCP_STATUS_HUB.md has {no_url} non-URL chars (> 2000).")

    # 4. Validate lessons/ == docs/lessons/
    lessons_dir = REPO_ROOT / "lessons"
    docs_lessons_dir = REPO_ROOT / "docs" / "lessons"
    if lessons_dir.exists():
        for src in sorted(lessons_dir.glob("*.html")):
            dst = docs_lessons_dir / src.name
            if not dst.exists() or src.read_bytes() != dst.read_bytes():
                raise RuntimeError(
                    f"Pre-flight FAILED: {src.relative_to(REPO_ROOT)} out of sync with {dst.relative_to(REPO_ROOT)}. "
                    "Run `uv run --offline python scripts/build_site.py` first."
                )

    # 5. Deterministic static site & visual lesson lint gate
    lint_script = REPO_ROOT / "scripts" / "lint_pages.py"
    lint_proc = run_cmd([sys.executable, str(lint_script)], check=False)
    if lint_proc.returncode != 0:
        raise RuntimeError(
            f"Pre-flight FAILED (lint_pages.py):\n{(lint_proc.stderr or lint_proc.stdout).strip()}"
        )

    print(f"[Pre-flight PASS] scripts/*.py, state.json, lessons/ sync, hub budget ({no_url} non-URL chars) & lint_pages.py")
    return no_url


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
    # If a stale local branch with the same name exists, delete it first
    exists = run_cmd(["git", "show-ref", "--verify", "--quiet", f"refs/heads/{target}"], check=False)
    if exists.returncode == 0:
        run_cmd(["git", "branch", "-D", target])
    run_cmd(["git", "checkout", "-b", target])
    return target


def open_pr(owner_repo: str, branch: str, title: str, body: str) -> tuple[int, str]:
    # Try `gh pr create` first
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

    # Check if an open PR already exists for this branch
    list_proc = run_cmd(
        ["gh", "pr", "list", "-R", owner_repo, "--head", branch, "--state", "open", "--json", "number,url"],
        check=False,
    )
    if list_proc.returncode == 0:
        prs = json.loads(list_proc.stdout)
        if prs:
            return int(prs[0]["number"]), prs[0]["url"]

    # Fallback to REST API (handles strict read-only GraphQL egress 403)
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


def refresh_memory_active_context() -> None:
    """Auto-refresh the hot Active Context block in automation/MEMORY.md from live repo truth."""
    from datetime import datetime, timedelta, timezone

    mem_path = REPO_ROOT / "automation" / "MEMORY.md"
    if not mem_path.exists():
        return
    text = mem_path.read_text(encoding="utf-8")
    start_tag = "<!-- AUTO-ACTIVE-CONTEXT:START -->"
    end_tag = "<!-- AUTO-ACTIVE-CONTEXT:END -->"
    if start_tag not in text or end_tag not in text:
        return

    state = json.loads((REPO_ROOT / "automation" / "state.json").read_text(encoding="utf-8"))
    linear = state.get("linear") or {}
    cst = timezone(timedelta(hours=8))
    now_cst = datetime.now(cst).strftime("%Y-%m-%d %H:%M (Asia/Shanghai)")
    lr_files = sorted(p.name for p in (REPO_ROOT / "learning-records").glob("*.md"))
    lr_text = ", ".join(f"`{name}`" for name in lr_files) if lr_files else "_none_"
    git_lines = [
        ln for ln in run_cmd(["git", "log", "-n", "3", "--format=%cs\t%h\t%s"], check=False).stdout.splitlines() if ln.strip()
    ]
    recent_md = "\n".join(
        f"  - `{parts[0]} {parts[1]}` {parts[2]}"
        for ln in git_lines
        if len((parts := ln.split("\t", 2))) == 3
    ) or "  - _none_"

    linear_line = (
        f"- **Command Channel**: Linear `{linear.get('team_key')}` / `{linear.get('project_name')}` "
        f"(label `{linear.get('command_label')}`)\n"
        if linear
        else ""
    )
    hot_block = (
        f"{start_tag}\n"
        f"- **Synced At**: {now_cst}\n"
        f"- **Study State**: Ch `{state.get('current_chapter')}` "
        f"(`passed={state.get('current_chapter_passed')}`, next=`{state.get('next_chapter')}`, "
        f"completion=`{state.get('completion_pct')}%`, Preporato=`{state.get('latest_preporato_score')}`)\n"
        f"{linear_line}"
        f"- **Verified Learning Records ({len(lr_files)})**: {lr_text}\n"
        f"- **Recent Merged Commits (`git log -n 3`)**:\n"
        f"{recent_md}\n"
        f"{end_tag}"
    )
    updated = re.sub(
        rf"{re.escape(start_tag)}[\s\S]*?{re.escape(end_tag)}",
        lambda _: hot_block,
        text,
        count=1,
    )
    if updated != text:
        mem_path.write_text(updated, encoding="utf-8")
        print("[Memory] Refreshed AUTO-ACTIVE-CONTEXT hot block in automation/MEMORY.md")


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish changes via auto/ncp-* branch + PR + 3-gate sync.")
    parser.add_argument("--slug", required=True, help="Short slug for auto/ncp-<slug> branch name.")
    parser.add_argument("--message", required=True, help="Git commit message (also default PR title).")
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
        refresh_memory_active_context()
        if args.paths:
            run_cmd(["git", "add", *args.paths, "automation/MEMORY.md"])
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
        "Pre-flight checks passed (scripts compile, `state.json`, `NCP_STATUS_HUB.md` budget, `lessons/` sync)."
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

    # Cleanly sync local main back to merged origin/main and remove temporary local branch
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
