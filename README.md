# NVIDIA Certification: NCA-GENL & NCP-GENL

Study knowledge base and hands-on lab workspace for **NVIDIA-Certified Professional: Generative AI LLMs (NCP-GENL)** (with **NCA-GENL** baseline diff).

## Knowledge Base (Antigravity-Ready)

- **Master Index**: [`kb/INDEX.md`](kb/INDEX.md) — Start here for all 10 official NCP-GENL Exam Domains, weights, curated references, and Google Drive links for files > 1 MB.
- **Antigravity Retrieval & Citation Guide**: [`kb/ANTIGRAVITY_GUIDE.md`](kb/ANTIGRAVITY_GUIDE.md)
- **Resource Verification & Audit Report**: [`kb/00-curation/resource-audit.md`](kb/00-curation/resource-audit.md)
- **Official Bilingual Study Guide**: [`kb/01-official-blueprint/ncp-genl-study-guide-official.md`](kb/01-official-blueprint/ncp-genl-study-guide-official.md)
- **NVIDIA Core Tech Stack Map**: [`kb/03-nvidia-stack/nvidia-tech-stack-map.md`](kb/03-nvidia-stack/nvidia-tech-stack-map.md)
- **Practice Tests & 8-Week Study Plan**: [`kb/04-practice-and-experience/exam-experience-and-strategy.md`](kb/04-practice-and-experience/exam-experience-and-strategy.md)

## Python Lab Environment Setup

This repository uses [`uv`](https://docs.astral.sh/uv/) to manage a reproducible Python 3.12 virtual environment with CPU PyTorch and core GenAI/LLM libraries (`transformers`, `datasets`, `peft`, `accelerate`, `langchain`, `openai`, `faiss-cpu`, `jupyterlab`, `pytest`, `ruff`).

```bash
uv sync
```

### Common Commands

```bash
# Run a Python script in the virtual environment
uv run python <script.py>

# Launch JupyterLab
uv run jupyter lab

# Run tests and linter
uv run pytest
uv run ruff check .
```
