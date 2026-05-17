# Healthcare ED Triage Support Assistant

> A **multi-agent Emergency Department triage support assistant** built with **LangGraph**.  
> Augments — never replaces — clinical judgment by producing structured triage assessments, recommended next actions, and a follow-up checklist with referenced rationale.

Runs **locally** via Ollama (default: `qwen2.5-coder`) — no cloud LLM keys required.

---

## What it does

Given a set of patient cases (structured vitals, free-text notes, history — possibly incomplete or inconsistent), the assistant returns for each patient:

- **Urgency assessment** — see now / can wait / missing info
- **Recommended next actions** — organized as **Immediate / Monitor / Escalate or Redirect**
- **Rationale** — brief explanation referencing clinical signals, triage guidance, prior patterns, or context
- **Follow-up checklist** — assign bed, notify clinician, request vitals, flag for reassessment, document handoff

---

## Architecture

A small team of specialized LangGraph agents coordinated by a supervisor node:

```
            ┌──────────────┐
  case ──▶  │  Supervisor  │ ──── routes to needed agent ────┐
            └──────┬───────┘                                  │
                   ▲                                          │
                   │                                          ▼
        ┌──────────┴──────────┐                  ┌────────────────────┐
        │                     │                  │                    │
   ┌────┴────┐         ┌──────┴──────┐    ┌──────┴─────┐    ┌─────────┴────┐
   │Researcher│        │ RAG Expert  │    │   Tools    │    │   Database   │
   │ (web /   │        │ (triage     │    │ (vitals,   │    │ (cases,      │
   │ context) │        │  guidance,  │    │  scoring,  │    │  history)    │
   └─────────┘         │  protocols) │    │  lookups)  │    └──────────────┘
                       └─────────────┘    └────────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │ Structured Triage  │
                    │   Report (JSON +   │
                    │    Markdown)       │
                    └────────────────────┘
```

### Agents

| Agent | Role |
|---|---|
| **Supervisor** | Coordinates routing — decides which specialist runs next, terminates when complete |
| **Researcher** | Gathers contextual information (history, comparable cases, external references) |
| **RAG Expert** | Retrieves relevant triage protocols / clinical guidance from a local vector store |

### Key features

- **Structured output** — every recommendation is categorized (`Immediate` / `Monitor` / `Escalate`) and linked back to a rationale
- **Local-first** — Ollama + a local vector store; no patient data leaves the machine
- **Pluggable tools** — vitals scoring, lookups, and reference fetchers are independent tool modules
- **Spec-tracked** — all behavior changes go through OpenSpec (`openspec/`)

---

## Sample output (illustrative)

```
Patient: PT-0042   |   Arrived 14:03   |   Age 58 M
─────────────────────────────────────────────────────
Urgency: SEE NOW (priority 2 of 5)

Rationale:
  • HR 122 / BP 92/58 / SpO2 91% on room air → meets criteria for
    early sepsis screening (qSOFA ≥ 2 with reported altered mental status).
  • Reported 3-day fever + productive cough → possible community-acquired
    pneumonia with sepsis features.

Immediate
  [ ] Place on monitored bed
  [ ] Draw labs: CBC, lactate, blood cultures x2, BMP
  [ ] Start broad-spectrum antibiotics within 1 hr (sepsis bundle)
  [ ] 30 mL/kg crystalloid bolus

Monitor
  [ ] Repeat vitals q15min
  [ ] Reassess mental status in 30 min

Escalate / Redirect
  [ ] Notify attending physician
  [ ] Consider ICU consult if lactate > 4 or persistent hypotension

Missing information
  • Allergy history
  • Last documented weight
```

> Sample is illustrative only and does **not** represent validated clinical guidance.

---

## Project layout

```
src/
├── main.py            # entry point
├── routes.py          # API routes
├── config.py          # settings / model wiring
└── team/
    ├── graph.py       # LangGraph StateGraph assembly
    ├── state.py       # TypedDict for case + report state
    ├── llm.py         # Ollama client wiring
    ├── database.py    # case / history persistence
    ├── agents/
    │   ├── supervisor.py
    │   ├── researcher.py
    │   └── rag_expert.py
    └── tools/         # vitals scoring, lookups, reference fetchers
data/                  # sample cases (gitkeep)
scripts/               # CLI runners
tests/                 # pytest suite
openspec/              # change-tracking specs
langgraph.json         # LangGraph CLI config
main.py                # top-level launcher
```

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Run via LangGraph dev server
langgraph dev

# Or run the single-entry demo
python main.py
```

Configure via `.env`:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5-coder:3b
```

Pull the model first: `ollama pull qwen2.5-coder:3b`

## Tech

- **LangGraph** — multi-agent orchestration with supervisor routing
- **LangChain Core** — message + tool abstractions
- **Ollama** — local LLM inference
- **Python 3.10+**
- **pytest** — test suite
- **OpenSpec** — change-tracking specs

## Disclaimer

This is a **portfolio / research project**, not a medical device. It is **not** intended for clinical use and has **not** been validated for patient care. Any sample outputs in this repository are illustrative only and must not be relied upon for real triage decisions.

## License

MIT — see [LICENSE](LICENSE).
