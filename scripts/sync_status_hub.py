"""Overwrite Zone A Google Doc (NCP_STATUS_HUB) in-place with deterministic deploy gates.

Hard verification gates (prevents marking INBOX_ACK as DONE before real deployment):
  Gate 1 — Clean working tree AND local HEAD SHA == remote `origin/main` SHA.
  Gate 2 — GitHub Pages build/deployment for exact `HEAD` SHA completed with `success`/`built`.
  Gate 3 — Every `--verify-url` returns HTTP 200 AND contains `--expect-marker`.
           If sandbox DNS blocks `*.github.io` (`socket.gaierror`), Gate 3 fails closed by
           default. Only with explicit `--allow-api-blob-fallback` does it verify the exact
           marker in `gh api repos/<owner>/<repo>/contents/docs/<rel>?ref=<HEAD>` (combined
           with Gate 2's completed Pages build for that exact SHA) and prints a loud warning.

Run:
    uv run --with markdown python scripts/sync_status_hub.py \
      --verify-url https://bicirci.github.io/nvidia-cert-NCA-NCP-GENL/lessons/0001-roc-auc-vs-pr-auc.html \
      --expect-marker "CMD-20261231-02"
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = REPO_ROOT / "automation" / "state.json"
HUB_MD_PATH = REPO_ROOT / "automation" / "NCP_STATUS_HUB.md"


def run_cmd(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=check)


def get_owner_repo() -> str:
    url = run_cmd(["git", "remote", "get-url", "origin"]).stdout.strip()
    m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
    if not m:
        raise RuntimeError(f"Cannot parse GitHub owner/repo from origin URL: {url}")
    return m.group(1)


def gate_1_git_parity() -> str:
    dirty = run_cmd(["git", "status", "--porcelain"]).stdout.strip()
    if dirty:
        raise RuntimeError(f"Gate 1 FAILED: working tree is not clean:\n{dirty}")

    local_sha = run_cmd(["git", "rev-parse", "HEAD"]).stdout.strip()
    remote_out = run_cmd(["git", "ls-remote", "origin", "refs/heads/main"]).stdout.strip()
    if not remote_out:
        raise RuntimeError("Gate 1 FAILED: `git ls-remote origin refs/heads/main` returned empty.")
    remote_sha = remote_out.split()[0]

    if local_sha != remote_sha:
        raise RuntimeError(
            f"Gate 1 FAILED: local HEAD ({local_sha}) != remote origin/main ({remote_sha}). Push first!"
        )
    print(f"[Gate 1 PASS] Clean tree & HEAD == origin/main == {local_sha}")
    return local_sha


def gate_2_pages_build(owner_repo: str, expected_sha: str, timeout_sec: int) -> None:
    deadline = time.time() + timeout_sec
    last_summary = "no build observed yet"
    while time.time() < deadline:
        # Check Actions pages-build-deployment run for exact SHA
        runs_proc = run_cmd(
            ["gh", "api", f"repos/{owner_repo}/actions/runs?head_sha={expected_sha}&per_page=10"],
            check=False,
        )
        run_ok = False
        if runs_proc.returncode == 0:
            data = json.loads(runs_proc.stdout)
            pages_runs = [
                r for r in data.get("workflow_runs", [])
                if "pages" in (r.get("name") or "").lower()
            ]
            if pages_runs:
                latest = sorted(pages_runs, key=lambda r: r.get("updated_at", ""), reverse=True)[0]
                status = latest.get("status")
                conclusion = latest.get("conclusion")
                last_summary = f"actions run status={status} conclusion={conclusion} sha={expected_sha[:7]}"
                if status == "completed":
                    if conclusion == "success":
                        run_ok = True
                    else:
                        raise RuntimeError(f"Gate 2 FAILED: GitHub Pages workflow failed ({last_summary}).")

        # Also check legacy Pages build endpoint
        build_proc = run_cmd(["gh", "api", f"repos/{owner_repo}/pages/builds/latest"], check=False)
        build_ok = False
        if build_proc.returncode == 0:
            b = json.loads(build_proc.stdout)
            b_commit = b.get("commit", "")
            b_status = b.get("status", "")
            last_summary += f" | pages_build commit={b_commit[:7]} status={b_status}"
            if b_commit == expected_sha:
                if b_status == "built":
                    build_ok = True
                elif b_status == "errored":
                    raise RuntimeError(f"Gate 2 FAILED: pages/builds errored ({b.get('error')}).")

        if run_ok or build_ok:
            # Prefer waiting briefly if Actions is still running while pages_build says built
            if run_ok or "in_progress" not in last_summary:
                print(f"[Gate 2 PASS] GitHub Pages deployed for {expected_sha[:7]} ({last_summary})")
                return

        time.sleep(5)

    raise RuntimeError(f"Gate 2 FAILED: timed out after {timeout_sec}s waiting for Pages ({last_summary}).")


def _url_to_docs_relpath(url: str, base_url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    base_parsed = urllib.parse.urlparse(base_url)
    base_path = base_parsed.path.rstrip("/")
    rel = parsed.path
    if rel.startswith(base_path):
        rel = rel[len(base_path):]
    rel = rel.lstrip("/") or "index.html"
    if rel.endswith("/"):
        rel += "index.html"
    return f"docs/{rel}"


def _verify_via_api_blob(owner_repo: str, expected_sha: str, url: str, base_url: str, marker: str) -> None:
    rel_path = _url_to_docs_relpath(url, base_url)
    proc = run_cmd(
        ["gh", "api", f"repos/{owner_repo}/contents/{rel_path}?ref={expected_sha}"],
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Gate 3 API fallback FAILED for {rel_path}: {proc.stderr.strip()}")
    payload = json.loads(proc.stdout)
    content = base64.b64decode(payload.get("content", "")).decode("utf-8", errors="ignore")
    if marker not in content:
        raise RuntimeError(
            f"Gate 3 API fallback FAILED: marker {marker!r} missing from {rel_path}@{expected_sha[:7]}."
        )
    print(
        f"[Gate 3 WARN-PASS via API blob] DNS blocked live fetch for {url}; verified {marker!r} in "
        f"{rel_path}@{expected_sha[:7]} (after Gate 2 Pages build=success). Confirm live HTTP externally!"
    )


def gate_3_live_urls(
    owner_repo: str,
    expected_sha: str,
    base_url: str,
    verify_urls: list[str],
    markers: list[str],
    allow_api_blob_fallback: bool,
) -> None:
    if not verify_urls:
        print("[Gate 3 SKIP] No --verify-url specified.")
        return
    if len(markers) == 1 and len(verify_urls) > 1:
        markers = markers * len(verify_urls)
    if len(markers) != len(verify_urls):
        raise ValueError("Provide either 1 --expect-marker or one per --verify-url.")

    for url, marker in zip(verify_urls, markers):
        last_err = ""
        dns_blocked = False
        for attempt in range(1, 5):
            bust = f"{'&' if '?' in url else '?'}_ncp_t={int(time.time())}"
            req = urllib.request.Request(
                url + bust,
                headers={"Cache-Control": "no-cache", "User-Agent": "ncp-sync-gate/1.0"},
            )
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    status = resp.getcode()
                    body = resp.read().decode("utf-8", errors="ignore")
                if status == 200 and marker in body:
                    print(f"[Gate 3 PASS] Live HTTP 200 + marker {marker!r} verified at {url}")
                    last_err = ""
                    break
                last_err = f"HTTP {status}, marker_found={marker in body}"
            except urllib.error.URLError as e:
                if isinstance(e.reason, socket.gaierror):
                    dns_blocked = True
                    last_err = f"DNS failure resolving host: {e.reason}"
                    break
                last_err = f"URLError: {e}"
            except Exception as e:  # noqa: BLE001
                last_err = str(e)
            time.sleep(5 * attempt)

        if last_err:
            if dns_blocked and allow_api_blob_fallback:
                _verify_via_api_blob(owner_repo, expected_sha, url, base_url, marker)
            else:
                raise RuntimeError(f"Gate 3 FAILED for {url}: {last_err}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify deployment gates and sync NCP_STATUS_HUB Google Doc.")
    parser.add_argument("--verify-url", action="append", default=[], help="Live Pages URL to verify (HTTP 200 + marker).")
    parser.add_argument("--expect-marker", action="append", default=[], help="Unique version/cmd_id marker expected in URL.")
    parser.add_argument("--wait-pages-timeout", type=int, default=180, help="Seconds to wait for Pages deployment.")
    parser.add_argument(
        "--allow-api-blob-fallback",
        action="store_true",
        help="ONLY when live HTTP fails with DNS gaierror in sandbox, verify marker via GitHub contents API at HEAD.",
    )
    parser.add_argument(
        "--md-path",
        default=str(HUB_MD_PATH),
        help="Markdown file to sync to Zone A Google Doc (defaults to automation/NCP_STATUS_HUB.md).",
    )
    parser.add_argument(
        "--metadata-only-skip-gates",
        action="store_true",
        help="Skip deployment gates ONLY for timestamp/PR_OPEN/FAILED notices (forbidden when marking new CMD DONE).",
    )
    args = parser.parse_args()

    def _render_md(text: str) -> str:
        try:
            import markdown as _md_mod

            return _md_mod.markdown(text, extensions=["tables"])
        except ModuleNotFoundError:
            from markdown_it import MarkdownIt

            rendered = MarkdownIt("commonmark", {"html": True}).enable("table").render(text)
            # Fix CommonMark CJK punctuation flanking bug for **bold** outside code spans
            parts = re.split(r"(<code>.*?</code>)", rendered, flags=re.DOTALL)
            for i in range(0, len(parts), 2):
                parts[i] = re.sub(r"\*\*([^*<>]+)\*\*", r"<strong>\1</strong>", parts[i])
            return "".join(parts)

    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    doc_id = state["status_hub_doc_id"]
    base_url = state["github_pages_url"]
    md_text = Path(args.md_path).read_text(encoding="utf-8")

    # Budget check (target 1,500–2,000 non-URL chars; hard cap 2,000)
    no_url_len = len(re.sub(r"https?://\S+", "", md_text))
    if no_url_len > 2000:
        raise ValueError(f"NCP_STATUS_HUB.md exceeds budget ({no_url_len} non-URL chars > 2000).")
    if no_url_len < 1500:
        print(f"[WARN] NCP_STATUS_HUB.md is concise ({no_url_len} non-URL chars < 1500 target floor).")

    if not args.metadata_only_skip_gates:
        owner_repo = get_owner_repo()
        local_sha = gate_1_git_parity()
        gate_2_pages_build(owner_repo, local_sha, args.wait_pages_timeout)
        gate_3_live_urls(owner_repo, local_sha, base_url, args.verify_url, args.expect_marker, args.allow_api_blob_fallback)
    else:
        print("[WARN] --metadata-only-skip-gates enabled; skipping deploy gates.")

    body = _render_md(md_text)
    body = re.sub(r'(?<!href=")(https?://[^\s<]+)', r'<a href="\1">\1</a>', body)
    html_doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>{body}</body></html>'

    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tmp:
        tmp.write(html_doc)
        tmp_path = Path(tmp.name)

    try:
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
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
