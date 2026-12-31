# Incident Audit — `CMD-20261231-01` False `DONE` Without GitHub Push

- **Audit Date (Asia/Shanghai)**: `2026-12-31 14:30 CST` (`2026-12-31T06:30Z`)
- **Triggered By**: Gmail `[NCP-CMD] CMD-20261231-02` (`2026-12-31 14:28 Asia/Shanghai`)

## 1. Directly Verified Facts
1. Zone A Google Doc (`1o8UFjcPGUKugd7vRvMXckqn8Py8_wv8Y0-EU_eQWhbw`) reached **revision 14** at `2026-12-31T06:05:18.501Z` (`14:05 CST`), containing `last_updated: 2026-12-31 14:01 (Asia/Shanghai)` and marking `CMD-20261231-01 | DONE` ("升级6卡图解规范并重构ROC/PR").
2. At the same time, GitHub remote `origin/main` had **0 commits** after `52a2fab` (`2026-12-29T11:26:28Z`), **0 PRs**, **1 branch** (`main`), **0 GitHub Pages runs** after `2026-12-29T11:26:31Z`, and `automation/state.json` on `origin/main` still excluded `CMD-20261231-01`.
3. Both `lessons/0001-roc-auc-vs-pr-auc.html` and `docs/lessons/0001-roc-auc-vs-pr-auc.html` remained on the Dec 29 dark/canvas layout (651 lines), which also contained a HiDPI canvas scaling bug (`cv.height = Math.floor(h * dpr)` overwriting the `height` attribute read on every redraw, multiplying `280 → 560 → 1120 → ...` on `dpr = 2`).

## 2. Proven Root Cause (and Newly Reproduced Blocker)
- **Architectural root cause (proven)**: `automation/AUTOMATION_RUNBOOK.md` previously ordered `scripts/sync_status_hub.py` **BEFORE** `git commit && git push origin main`, and `scripts/sync_status_hub.py` performed **zero verification** of remote Git SHA parity, GitHub Pages build status, or deployed HTML markers.
- **Reproduced push blocker (observed `2026-12-31 14:35 CST`)**: Running `git push origin main` on commit `04ea397` succeeded on `--dry-run` (`52a2fab..04ea397 main -> main`) and `gh api` confirmed `permissions.push: true` with `protected: false`, **but the actual `POST /bicirci/nvidia-cert-NCA-NCP-GENL.git/git-receive-pack` failed in ~1 ms with `HTTP/2 403`, `content-type: text/plain; charset=utf-8`, `content-length: 49`, and NO `x-github-request-id` header** (indicating the remote environment proxy/credential gateway blocked the push before reaching GitHub). Also observed in this sandbox: `pypi.org` and `bicirci.github.io` fail DNS resolution (only `github.com` / `api.github.com` / Google APIs resolve).
- **Why `CMD-20261231-01` appeared as false `DONE`**: Each scheduled `/automation` run executes in an isolated ephemeral VM. Updating Google Doc with `DONE` *before* verifying `git push` meant that when the earlier `14:00 CST` run hit a push failure (stderr from that earlier ephemeral VM is not mounted here, though the exact same `HTTP/2 403` proxy block reproduced at `14:35 CST`), local edits vanished while the prematurely synced Google Doc falsely persisted `DONE`.

## 3. Remediations Implemented
1. **Hard 3-Gate Verification in `scripts/sync_status_hub.py`**:
   - **Gate 1**: Working tree clean (`git status --porcelain` empty) and `git rev-parse HEAD == git ls-remote origin refs/heads/main`.
   - **Gate 2**: GitHub Pages deployment for that exact `HEAD` SHA completed with `success` / `built`.
   - **Gate 3**: Live Pages URL returns HTTP `200` and contains the unique `--expect-marker` (`CMD-20261231-02` / `v2-6card-svg`). If sandbox DNS blocks `*.github.io` (`socket.gaierror`), Gate 3 fails closed by default; only with explicit `--allow-api-blob-fallback` does it cross-check the exact blob at `HEAD` via `gh api` alongside Gate 2 and logs a warning to verify HTTP externally.
2. **Runbook Reorder (`automation/AUTOMATION_RUNBOOK.md`)**: `git commit && git push origin main` MUST now complete and pass Gates 1–3 **before** `scripts/sync_status_hub.py` is allowed to mark any command `DONE` in Zone A Google Doc.
3. **Single Source of Truth (`scripts/build_site.py`)**: `lessons/` is the sole source; `build_site.py` prunes stale `.html` files in `docs/lessons/` before copying, and preserves pre-built `docs/tutorials/` & `docs/glossary.html` when Python-`markdown` is unavailable offline (avoiding CommonMark CJK bold mangling).
4. **Canvas Bug Eliminated (`lessons/0001-roc-auc-vs-pr-auc.html`)**: Rebuilt under the 6-card intuitive storyboard standard with 100% responsive inline `<svg viewBox="...">` (0 `<canvas>` elements), light mobile-first palette, `padL >= 62` y-axis clearance, and pixel-aligned paired card headers.
