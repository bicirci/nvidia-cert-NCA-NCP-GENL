# Incident Audit — `CMD-20261231-01` False `DONE` Without GitHub Push

- **Audit Date (Asia/Shanghai)**: `2026-12-31 14:30 CST` (`2026-12-31T06:30Z`)
- **Triggered By**: Gmail `[NCP-CMD] CMD-20261231-02` (`2026-12-31 14:28 Asia/Shanghai`)

## 1. Directly Verified Facts
1. Zone A Google Doc (`1o8UFjcPGUKugd7vRvMXckqn8Py8_wv8Y0-EU_eQWhbw`) reached **revision 14** at `2026-12-31T06:05:18.501Z` (`14:05 CST`), containing `last_updated: 2026-12-31 14:01 (Asia/Shanghai)` and marking `CMD-20261231-01 | DONE` ("升级6卡图解规范并重构ROC/PR").
2. At the same time, GitHub remote `origin/main` had **0 commits** after `52a2fab` (`2026-12-29T11:26:28Z`), **0 PRs**, **1 branch** (`main`), **0 GitHub Pages runs** after `2026-12-29T11:26:31Z`, and `automation/state.json` on `origin/main` still excluded `CMD-20261231-01`.
3. Both `lessons/0001-roc-auc-vs-pr-auc.html` and `docs/lessons/0001-roc-auc-vs-pr-auc.html` remained on the Dec 29 dark/canvas layout (651 lines), which also contained a HiDPI canvas scaling bug (`cv.height = Math.floor(h * dpr)` overwriting the `height` attribute read on every redraw, multiplying `280 → 560 → 1120 → ...` on `dpr = 2`).

## 2. Confirmed Root Cause
- **Architectural root cause (proven)**: `automation/AUTOMATION_RUNBOOK.md` previously ordered `scripts/sync_status_hub.py` **BEFORE** `git commit && git push origin main`, and `scripts/sync_status_hub.py` performed **zero verification** of remote Git SHA parity, GitHub Pages build status, or deployed HTML markers.
- **Sandbox policy root cause (confirmed via `github` skill + live reproduction at `2026-12-31 14:35 CST`)**:
  - `git push --dry-run origin main` succeeded and `gh api` confirmed `viewerPermission: ADMIN` / `protected: false`, **but `POST .../git-receive-pack` to `main` was blocked in ~1 ms with `HTTP/2 403` (`content-length: 49`, no `x-github-request-id`)**.
  - Per the Antigravity `github` plugin specification, the remote sandbox blocks direct pushes to `main`/`master` (`HTTP 403`, `not allowed by policy`) by default when Turbo / `git.update` on `main` is not available; outbound DNS also restricts non-plugin hosts (`pypi.org`, `bicirci.github.io`).
- **Why `CMD-20261231-01` appeared as false `DONE`**: Because each scheduled run executes in an ephemeral VM, writing `DONE` to Zone A Google Doc *before* verifying push/merge meant that when direct push to `main` was blocked with `403`, local edits vanished while the prematurely synced Google Doc falsely persisted `DONE`.

## 3. Remediations Implemented
1. **Adopted Feature Branch + Pull Request Workflow (`automation/AUTOMATION_RUNBOOK.md`)**:
   - Remote automation pushes changes to a feature branch (`git push -u origin <branch>`) and opens a PR targeting `main` (using REST API fallback `gh api -X POST repos/.../pulls` if GraphQL returns 403).
   - Zone A Google Doc is marked **`PR_OPEN`** (with clickable PR link) while awaiting user merge — **never `DONE`** until the PR is merged into `main` and GitHub Pages builds that commit.
2. **Hard 3-Gate Verification in `scripts/sync_status_hub.py`**:
   - **Gate 1**: Working tree clean and `HEAD == origin/main`.
   - **Gate 2**: GitHub Pages deployment for that exact `HEAD` SHA completed with `success` / `built`.
   - **Gate 3**: Live Pages URL returns HTTP `200` + unique `--expect-marker` (`CMD-20261231-02` / `v2-6card-svg`), with explicit `--allow-api-blob-fallback` for environments where sandbox DNS blocks `*.github.io`.
3. **Single Source of Truth (`scripts/build_site.py`)**: `lessons/` is the sole source; `build_site.py` prunes stale `.html` files in `docs/lessons/` before copying, and preserves pre-built `docs/tutorials/` & `docs/glossary.html` when Python-`markdown` is unavailable offline.
4. **Canvas Bug Eliminated (`lessons/0001-roc-auc-vs-pr-auc.html`)**: Rebuilt under the 6-card intuitive storyboard standard with 100% responsive inline `<svg viewBox="...">` (0 `<canvas>` elements), light mobile-first palette, `padL >= 62` y-axis clearance, and pixel-aligned paired card headers.
