# NOTES.md — Teaching Preferences & Working Notes

> Persistent scratchpad for user teaching preferences, pacing, and meta-feedback (per `/teach-ncp-genl`).

- **Curriculum Order**: Follow natural LLM lifecycle — 2 NCA foundation chapters (Ch 1–2) first, then 10 NCP professional chapters (Ch 3–12) in `kb/CURRICULUM.md`.
- **Tutorial Style**: Reject fragmented bullet-point cheat sheets. Every section must read like a cohesive professional tutorial (O'Reilly / fast.ai / 3Blue1Brown style) with a running worked example, concrete numbers, and strict 6-part structure (`GEMINI.md`).
- **Visuals (Updated 2026-12-31, `CMD-20261231-03`)**: Do NOT spam single-point HTML widgets upfront, and reject sprawling 6+ card decks or bloated optional labs. Every on-demand interactive HTML lesson must: explain the core concept in plain language FIRST before any diagram, contain **at most 3 focused cards**, use pure inline `<svg>` (`0 <canvas>`, zero missing-glyph symbols like `✓`/`✗`/`▯`), and inherit the single canonical top navigation bar (`首页 / 教程 / PPT / 闪卡 / 图解 / 术语表`).
- **Pacing & Mastery Gates**: Go point-by-point with 1 anti-leak Formative Check per point; run daily wrap-up (interleaved novel-scenario quiz + Feynman reverse teaching) once the day's points are cleared.
- **Purchased Resources**: User owns **Preporato** (7 full mock exams + GPU Sandbox labs) — align chapter wrap-ups with corresponding Preporato labs and milestone tests.
- **Language & Bilingual Exam Terms**: Teach and discuss in Chinese, AND **explicitly annotate every exam-relevant technical term bilingually** (`中文（English Term）`) on first appearance, syncing all new terms into `kb/GLOSSARY.md`.
- **Running Domain Example (Embodied AI)**: Replace generic fintech/ad-hoc examples with **Embodied AI / Robotics（具身智能/机器人）** scenarios throughout Chapters 1–12 (e.g., robotic manipulation/navigation sensors, VLA/LLM robot policies, NVIDIA Isaac/Jetson/NeMo/TensorRT-LLM deployment).
- **Zero Dangling Jargon Rule**: Never drop a method/library name (e.g., `RobustScaler`, `log1p`, `IQR`) without first explaining its intuitive meaning and formula/mechanism.
