# Healthcare ED Triage Support Assistant

A multi-agent **Emergency Department triage assistant** built with **LangGraph** that helps clinicians make fast, structured triage decisions during high-volume periods.

> Augments — never replaces — clinical judgment. The assistant produces structured recommendations and a follow-up checklist with explanations of why each action is suggested.

---

## What it does

Given a set of patient cases (structured vitals, free-text notes, history — possibly incomplete or inconsistent), the assistant returns:

- A **triaged urgency assessment** for each patient (see now / can wait / missing info)
- **Recommended next actions** organized as **Immediate / Monitor / Escalate or Redirect**
- A brief **rationale** referencing clinical signals, triage guidance, prior patterns, or context
- A **follow-up checklist** (assign bed, notify clinician, request vitals, flag for reassessment, document handoff)

## Architecture

LangGraph orchestrates a small set of specialized agents that ingest cases, retrieve relevant context, classify urgency, propose actions, and synthesize a structured triage report. Designed to run locally against an Ollama-served model (default: `qwen2.5-coder`) — no external API calls required for the core flow.

```
src/        # agent nodes, graph wiring, prompts
data/       # sample cases, triage references
vectorstore/# local embeddings store for retrieval
scripts/    # CLI runners
tests/      # pytest suite
```

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Run the LangGraph app
langgraph dev
# or run the single-entry demo
python main.py
```

Configuration via `.env` (Ollama base URL, model name, etc.).

## Tech

- **LangGraph** — multi-agent orchestration
- **Ollama** — local LLM inference
- **Python 3.10+**
- **pytest** for tests
- **OpenSpec** for change tracking (`openspec/`)

## Disclaimer

This is a **portfolio / research project**, not a medical device. It is not intended for clinical use and has not been validated for patient care.

## License

MIT
