---
name: ncp-daily-pregen
description: Pure-pointer skill for running the NVIDIA NCA/NCP-GENL daily pre-generation workflow via automation/workflows/ncp-daily-pregen.md and automation/EXTRA_TASKS.md.
---

Run the `ncp-daily-pregen` workflow for `/home/antigravity/bicirci/nvidia-cert-NCA-NCP-GENL` (all timestamps in `Asia/Shanghai`):

1. Sync repo: `git checkout main && git pull --rebase origin main`.
2. Read `automation/MEMORY.md` and `automation/state.json`.
3. Follow `automation/workflows/ncp-daily-pregen.md` as the single source of truth.
4. Process matching `## Pending` items (`[ncp-daily-pregen]` or `[all]`) in `automation/EXTRA_TASKS.md`.
5. Publish repo changes via `scripts/publish_auto_pr.py` per `GEMINI.md` Section IV, then report a concise summary.
