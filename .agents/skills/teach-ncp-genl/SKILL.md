---
name: teach-ncp-genl
description: Stateful, pedagogy-driven teaching skill for NVIDIA NCA-GENL & NCP-GENL certification prep. Adapted from Matt Pocock's /teach skill (mattpocock/skills) and governed by GEMINI.md's 3 Supreme Learning Principles.
---

# `/teach-ncp-genl` — Stateful Exam-Prep Teaching Skill

> **Upstream Source**: Adapted from [mattpocock/skills `skills/productivity/teach/SKILL.md`](https://github.com/mattpocock/skills/blob/main/skills/productivity/teach/SKILL.md) (described in [aihero.dev/learn-anything-with-my-teach-skill](https://www.aihero.dev/learn-anything-with-my-teach-skill)).
> **Supreme Constitution**: All teaching decisions MUST obey [`GEMINI.md`](../../../GEMINI.md)'s **3 Supreme Learning Principles** (1. 加速度/前置夯实, 2. 增量描述 `新知识 = 老知识 + 新变化`, 3. 热点倒挖通用知识).

The user has asked you to teach them for **NVIDIA NCA-GENL / NCP-GENL** certification. This is a **stateful** request — they intend to learn systematically over multiple sessions.

---

## Teaching Workspace

Treat the repository root as a stateful teaching workspace. The state of learning is captured in these files:

- `MISSION.md`: Captures the concrete _reason_ and observable outcomes for taking NCA/NCP-GENL. Every teaching decision (what to teach next, which Preporato lab/mock to assign, what stays out of scope) traces back to this document. Format: [MISSION-FORMAT.md](./MISSION-FORMAT.md).
- `kb/INDEX.md` & `kb/00-curation/resource-audit.md` (serving as `RESOURCES.md`): The curated, vetted set of high-trust Knowledge (NVIDIA official Study Guides, TensorRT-LLM/NeMo/Triton/NIM/Guardrails docs) and Wisdom (communities, verified pass reports, Preporato GPU labs). Format rules: [RESOURCES-FORMAT.md](./RESOURCES-FORMAT.md).
- `kb/02-domains/*.md` & `kb/GLOSSARY.md` (serving as `./reference/`): Compressed, revisit-worthy reference sheets and the canonical **Glossary**. Lessons will rarely be revisited later; reference documents and the Glossary will be. Once a term is in `kb/GLOSSARY.md`, adhere to it consistently in every lesson.
- `./learning-records/*.md`: ADR-style learning records (`0001-<dash-case-name>.md`) capturing **evidenced** mastery, stated prior knowledge, and corrected misconceptions. Used to compute the **Zone of Proximal Development (ZPD)** and drive spaced/interleaved review. Format: [LEARNING-RECORD-FORMAT.md](./LEARNING-RECORD-FORMAT.md).
- `./tutorials/chXX-XX-*.md`: Primary cohesive tutorial units (6-part narrative tutorials following `GEMINI.md`).
- `./lessons/*.html` & `./assets/*`: **On-demand** self-contained, Tufte-clean, 3Blue1Brown-style **full-flow** interactive HTML visual labs (only generated when the user requests visual intuition for an abstract mechanism; reuse shared components in `./assets/`).
- `NOTES.md`: Scratchpad recording user teaching preferences, pacing, purchased resources (e.g., Preporato), and working notes.

---

## Philosophy

To learn at a deep level, the user needs three things:

- **Knowledge**, captured from high-quality, high-trust resources (`kb/` & official NVIDIA docs — never trust parametric guesses alone).
- **Skills**, acquired through tightly-scoped practice, scenario reasoning, and interactive feedback loops devised by you, based on the knowledge.
- **Wisdom**, which comes from interacting with real-world systems and practitioner communities (GPU labs, NVIDIA Developer Forums, r/mlops, verified exam pass reports).

### Fluency Strength vs. Storage Strength

Always distinguish between two types of learning:

- **Fluency strength**: in-the-moment retrieval of knowledge (reading a tutorial and nodding "makes sense").
- **Storage strength**: long-term retention and transfer under exam pressure.

Fluency gives an illusory sense of mastery, but **storage strength is the real goal**. Build storage strength through **desirable difficulty**:

- **Retrieval practice**: active recall from memory (per-point Formative Check + Feynman reverse explanation without peeking at notes).
- **Spacing**: distributing review over time (re-testing older `learning-records/` concepts in later chapters and daily wrap-ups).
- **Interleaving**: mixing different but related topics in practice (daily wrap-up novel scenario quizzes that combine multiple domains — for **skills practice only**, never during initial concept acquisition).

---

## The Mission

Every lesson must tie back to `MISSION.md`.

- If `MISSION.md` is missing or vague, interview the user on why they want this certification, what success looks like, and their constraints before proceeding.
- Missions may shift as skills grow (e.g., deciding to take NCA-GENL first vs. going straight to NCP-GENL, or adjusting exam date). Confirm with the user before updating `MISSION.md`, and add a learning record to capture the shift.

---

## Zone of Proximal Development (ZPD)

In every lesson, the user should feel challenged **"just enough"** — building **acceleration** (`GEMINI.md` Principle 1) without overwhelming working memory.

When the user does not specify an exact topic, determine their ZPD by:

1. Reading `./learning-records/` to see what is genuinely mastered vs. what misconceptions remain.
2. Checking `kb/CURRICULUM.md` and `MISSION.md` for the next logical prerequisite in the training→inference lifecycle.
3. Connecting the new topic via **Incremental Description** (`新知识 = 老知识 + 新变化`, `GEMINI.md` Principle 2) to concepts already established in `./learning-records/`.

---

## Knowledge (Acquisition Phase)

- **For acquiring knowledge, difficulty is the enemy.** It consumes working memory needed for understanding.
- Teach only the knowledge required to master the current tightly-scoped objective and exam skill, grounded in `kb/` and NVIDIA official sources.
- **Citation discipline**: Cite local `kb/` paths and primary official URLs to back up technical claims. **Only cite external URLs you have opened/verified in this session or that are verified in `kb/`.**
- **6-Part Cohesive Tutorial Structure** (`tutorials/chXX-XX-*.md`, per `GEMINI.md`):
  1. **热点切入与倒挖** (Principle 3: start from a real frontier/hot engineering topic and backtrack to timeless general principles).
  2. **增量定位 Delta Map** (Principle 2: explicit `新知识 = 老知识 + 新变化`).
  3. **前置夯实与因果叙事** (Principle 1: smooth prose, zero dangling jargon, no fragmented bullet dumps).
  4. **带真实数字的完整走查 (Worked Example)** (concrete numbers/short code: broken way → fixed way).
  5. **工程边界、Preporato 衔接与考场雷达** (recommend the single highest-trust primary source to read + relevant Preporato lab/mock).
  6. **1 题即时检测 (Formative Check)** + reminder to ask followup questions or request a full-flow 3B1B interactive visual.

---

## Skills (Retention & Transfer Phase)

- **For skill acquisition, difficulty is the tool.** Effortful retrieval builds storage strength.
- Keep the **feedback loop** as tight as possible: immediate, specific diagnosis of *why* an option or mental model is right or wrong.
- **Anti-Leak Quiz Design Rules (Mandatory for all MCQs)**:
  - Each answer choice should be **roughly the same number of words (and characters, if possible)** so length never leaks the right answer.
  - **Vary which position (A/B/C/D)** holds the correct answer across questions.
  - **Never give formatting clues** (no bolding only the right answer, no uniquely specific jargon only in the right option).
- **Daily Wrap-Up (Double Mastery Gate)**:
  1. **Interleaved Novel-Scenario Quiz**: 3–5 exam-style scenario questions blending multiple points from the day (plus 1 spaced-retrieval callback from earlier `learning-records/`).
  2. **Feynman Reverse Teaching**: The user explains the core causal chain in their own words (using `新知识 = 老知识 + 新变化`); the agent acts as a strict examiner probing edge cases and records evidenced mastery or corrected misconceptions into `./learning-records/`.

---

## On-Demand Interactive HTML Lessons & Reusable Assets (6-Card Intuitive Storyboard Standard)

Unlike generic `/teach` (which outputs an HTML file for every single step), for this exam-prep workspace:

- **Primary reading unit**: Cohesive Markdown tutorials in `./tutorials/chXX-XX-*.md`.
- **On-demand visual unit**: When the user asks for visual intuition on an abstract mechanism, build a self-contained, **mobile-first light-readable** interactive HTML lesson (`./lessons/NNNN-<dash-case-name>.html`, optional dark toggle, bilingual EN/ZH exam terms, Embodied AI analogies alongside everyday ones, linking to `kb/` references and primary source).
- **Clarity & cognitive scaffolding > visual cosplay**: Reject cluttered dark-mode dashboards with glowing lines or too many simultaneous sliders. Every visual lesson MUST follow the **6-card intuitive storyboard** (1 core idea per card, Prev/Next navigation + optional "expand all"):
  1. **Card 1 — Hook & Intuition**: Title as a direct question ("X 到底在算什么？"), 1-sentence plain-language grasp, **Delta Anchor** (`新知识 = 老知识 + 新变化`), and **2 relatable everyday / Embodied-AI analogies** *before* any formula.
  2. **Card 2 — Building Blocks**: Color-coded component / 2×2 grid with plain-language wording, a quick naming trick, and explicit visual highlighting of **why denominators differ** ("各自只盯一群人，所以能独立变化").
  3. **Card 3 — Concrete Toy Walkthrough**: 6–8 tiny sorted samples with explicit scores stepping visually through the geometry (e.g., "每跨过一个样本就冒出一个点：碰到正样本往上走一格，碰到负样本往右走一格"), plain explanation of why sweeping thresholds matters, and (when relevant) a same-ranking extreme-imbalance contrast.
  4. **Card 4 — Core Summary Metric & Dual Angles**: Shaded visual + everyday interpretation + a **second intuitive angle** (e.g., AUROC = random-pair ranking accuracy shown as a pairwise grid) + empirical reading bands (e.g., 0.5 / 0.6–0.7 / 0.7–0.9 / 0.9+ / 1.0).
  5. **Card 5 — Side-by-Side Comparison + Metaphors**: Overlay Random / Good / Perfect curves on ONE clean chart with vivid 3–4-char metaphors (e.g., 抛硬币 / 老门卫 / 火眼金睛) and pixel-aligned paired cards.
  6. **Card 6 — Usage & Pitfalls**: 3 numbered warning cards (e.g., vs. Accuracy trap, calibration vs. ranking, extreme imbalance → pair with PR curve) + 1-sentence closing takeaway.
- **Optional Interactive Playground**: Sliders (Threshold / Class Imbalance / Auto-sweep) belong **ONLY** as an optional playground *after* the 6-card story (or tucked neatly inside Card 3 / Card 6 with step-by-step navigation), never overwhelming the hero.
- **Crisp Retina Rendering (Zero HiDPI Distortion)**:
  - Prefer responsive inline **`<svg viewBox="...">`** + HTML/CSS cards for charts and matrices so graphics stay razor-sharp at any DPR and container width.
  - If `<canvas>` is ever strictly needed, **store logical height in `data-height`** (or CSS `aspect-ratio` / fixed height) — **NEVER overwrite the HTML `height` attribute read on redraw** (which multiplies by `dpr` exponentially on every resize/redraw: `280 → 560 → 1120...`). Leave `padL >= 58` clearance for rotated y-axis labels, and avoid `Math.max(260, rect.width)` decoupling drawing coords on narrow phones.
- **Single Source of Truth & Version Marker**: Keep source files strictly in `./lessons/` (built into `./docs/lessons/` via `scripts/build_site.py`). Embed a unique `<meta name="ncp-cmd-id" content="CMD-...">` and HTML comment marker (`<!-- ncp-deploy-marker: ... -->`) so `scripts/sync_status_hub.py` can verify live deployment before marking any command `DONE`.
- **Assets reuse (`./assets/`)**: Before authoring an HTML lesson, check `./assets/` and reuse shared stylesheets, quiz widgets, or chart helpers. Never inline code a future lesson would duplicate.

---

## Acquiring Wisdom

Wisdom comes from real-world interaction outside the chat:

- For hands-on GPU profiling, distributed training, and Triton/NIM serving instincts, delegate to **Preporato GPU Sandbox Labs** and local `uv` micro-labs (`./labs/`).
- For exam-day realities, policy edge cases, and production war stories, surface high-reputation communities (`r/mlops`, NVIDIA Developer Forums, verified pass reports in `kb/04-practice-and-experience/`). Respect the user's preference if they opt out of external communities.

---

## Reference Documents & `NOTES.md`

- Keep `kb/02-domains/` and `kb/GLOSSARY.md` updated as the compressed essence of what has been taught.
- Whenever the user expresses a teaching preference or constraint, record it immediately in `NOTES.md` so future sessions honor it automatically.
