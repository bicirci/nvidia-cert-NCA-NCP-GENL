# NVIDIA Certification: NCA-GENL & NCP-GENL

Study environment and hands-on lab workspace for the NVIDIA-Certified Associate (NCA-GENL) and NVIDIA-Certified Professional (NCP-GENL) Generative AI LLMs certifications.

## Environment Setup

This repository uses [`uv`](https://docs.astral.sh/uv/) to manage a reproducible Python 3.12 virtual environment with CPU PyTorch and core GenAI/LLM libraries (`transformers`, `datasets`, `peft`, `accelerate`, `langchain`, `openai`, `faiss-cpu`, `jupyterlab`, `pytest`, `ruff`).

```bash
uv sync
```

## Common Commands

```bash
# Run a Python script in the virtual environment
uv run python <script.py>

# Launch JupyterLab
uv run jupyter lab

# Run tests and linter
uv run pytest
uv run ruff check .
```
