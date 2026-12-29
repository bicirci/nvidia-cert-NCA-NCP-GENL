# RESOURCES.md Format

In this workspace, `kb/INDEX.md` and `kb/00-curation/resource-audit.md` fulfill the role of `RESOURCES.md`: the curated set of trusted sources for NCA/NCP-GENL. Knowledge for tutorials must be drawn from here, not from parametric guesses.

## Rules

- **High-trust only.** Prefer primary sources (NVIDIA official Study Guides, TensorRT-LLM / NeMo / Triton / NIM / Guardrails docs) and strongly moderated communities. Leave out marketing dressed as education or unverified exam dumps.
- **Annotate every entry.** Add what it covers, exam domains, and when to reach for it.
- **Group by Knowledge / Wisdom.** Knowledge = authoritative docs & guides; Wisdom = communities, verified pass reports, and hands-on GPU sandboxes (Preporato).
- **Surface gaps explicitly.** List missing areas in a `## Gaps` section to drive targeted search.
- **Prune ruthlessly.** Remove or downgrade broken (404), shallow, or off-mission sources.
- **Large files (> 1MB).** Upload to Google Drive (`NVIDIA-NCP-GENL-Study-Materials`) and keep only a Markdown pointer/conversion with both `gdrive_url` and `source_url` in Git.
