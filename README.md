# HarborDesk — AI Customer Support Chatbot

An AI-assisted portfolio project by **Raj Rathi**. HarborDesk is a responsive customer-support workspace for a fictional retail store, built around explainable natural-language intent retrieval and policy-grounded answers.

## Highlights

- **40 original synthetic knowledge records** across five categories: Orders, Delivery, Returns, Payments and Account.
- Low-latency local lexical retrieval: normalized tokens, explicit synonym mapping, inverse-document-frequency weighting and scored alias matching. No external inference calls, API key or paid model.
- Source-linked answers with relevance (not a probability), matched policy IDs, next-step guidance, a constrained multi-turn follow-up, ambiguity clarification and unsupported-question abstention.
- Pattern-based sensitive-content warnings; explicit human handoff requests; local ticket drafts (no actual ticket submission).
- Searchable knowledge base, quality analytics, downloadable JSON transcripts, knowledge, benchmark and ticket drafts.
- Reproducible suite of **48 authored regression cases**, including 40 support policy cases and 8 guardrail/context cases. **70 automated Python unit/API tests**; Playwright desktop/mobile regression workflow.
- Python, FastAPI, Pydantic, HTML/CSS, vanilla JavaScript, Docker, GitHub Actions and Render-compatible deployment.

## Architecture

```
Responsive browser UI ── HTTP JSON ── FastAPI
                                        │
                           intent retrieval + guardrails
                                        │
                         40 policy records (local JSON)
                                        │
                       benchmark suite / policy evidence
```

The service is stateless. The client maintains the current conversation and local ticket drafts in browser memory. Refresh clears them. No real orders, customer accounts, helpdesk systems or payment services are connected. Do not enter sensitive information.

## Run locally

Python 3.12 recommended.

```bash
python -m venv .venv
# Activate the virtual environment for your platform
pip install -r requirements.txt
python -m uvicorn harbordesk.server:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and interactive API docs at http://127.0.0.1:8000/docs.

### Try these questions

- How long until my refund arrives?
- What should I do next?
- I entered the wrong delivery address.
- How can I enable two-factor authentication?
- Refund (clarification)
- Talk to a human agent (local ticket draft)

## API

| Method | Path | Purpose |
|---|---|---|
| GET | /api/health | Service, version, deployed commit and counts |
| GET | /api/knowledge | 40 public policy records |
| GET | /api/benchmark | Expected/observed regression outcomes |
| POST | /api/chat | Retrieval, context, evidence and engine time |
| GET | /docs | Interactive OpenAPI documentation |

Example:

```bash
curl -X POST http://localhost:8000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"How long until my refund arrives?"}'
```

Use a returned source ID as `last_id` with a supported follow-up question. No sensitive data should be provided.

## Validation

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
python -m harbordesk.engine
node --check web/app.js
pip install 'playwright>=1.50,<2'
python -m playwright install chromium
python tests/ui_check.py --screenshots test-results
# For an already deployed app:
# python tests/ui_check.py --url https://YOUR-APP.onrender.com --screenshots test-results/live
```

GitHub Actions runs independent Python/API and browser jobs, saves responsive screenshots and checks every authored expected outcome. The benchmark is designed alongside the dataset, so 48/48 agreement is not independently validated AI accuracy. The engine time in the UI excludes hosting and network latency.

## Deploy to Render

Create a Python web service from this repository on the free plan, with:

- Build: `pip install -r requirements.txt`
- Start: `uvicorn harbordesk.server:app --host 0.0.0.0 --port $PORT`
- Health check: `/api/health`

No secrets or databases are required; free hosting can have cold starts. Docker is also supported.

## Limitations

This is an English, deterministic information-retrieval chatbot, not an LLM, real customer support agent or general conversational AI. It provides policies for an entirely fictional store. Ambiguity and privacy checks are limited and require production-grade evaluation before real-world use. Human handoff is only a local draft, and policy relevance scores are not confidence probabilities.
