---
name: ncp-cmd-sync
description: Pure-pointer skill for running the NVIDIA NCA/NCP-GENL command sync workflow via automation/workflows/ncp-cmd-sync.md and automation/EXTRA_TASKS.md.
---

Run the `ncp-cmd-sync` workflow for `/home/antigravity/bicirci/nvidia-cert-NCA-NCP-GENL` (all timestamps in `Asia/Shanghai`):

1. Sync repo: `git checkout main && git pull --rebase origin main`.
2. Read `automation/MEMORY.md` and `automation/state.json`.
3. Follow `automation/workflows/ncp-cmd-sync.md` as the single source of truth.
4. Process matching `## Pending` items (`[ncp-cmd-sync]` or `[all]`) in `automation/EXTRA_TASKS.md`.
5. Publish repo changes via `scripts/publish_auto_pr.py` per `GEMINI.md` Section IV, then report a concise summary.
