# AGENTS.md

Short instructions for AI coding agents. Details and architecture rules: `CLAUDE.md`, `CONTRIBUTING.md`, `README.md`.

## Purpose

LLM multi-agent market simulation: simulates trade buyers, category managers and consumers
before a product launch, using industry packs with persona YAML files.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -e ".[dev]"        # pytest, ruff
cp .env.example .env           # LLM API keys, never commit
```

## Test and lint

```bash
ruff check .
ruff format --check .
pytest tests/ -q
MARKET_SWARM_MOCK=1 python -m market_swarm simulate --product examples/oat-bar-protein.yaml --quiet
```

CI (`.github/workflows/ci.yml`) runs these on Python 3.11 and 3.12.

## Rules (see CLAUDE.md)

- Python 3.11+, type hints, Pydantic v2 models.
- New industries = new pack under `industry_packs/`, never industry logic in `engine.py`.
- Never use real person or company names in personas or examples.
- Every output stays labeled as AI-generated simulation (AI Act Art. 50).

## Pull requests

- One feature/task per branch and PR; fill in `.github/PULL_REQUEST_TEMPLATE.md`.
- CI must be green before merge.

## Never

- Commit `.env`, API keys or secrets.
- Push directly to `main`.
