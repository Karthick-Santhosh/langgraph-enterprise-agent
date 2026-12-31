# LangGraph Enterprise Agent 🤖

Multi-agent enterprise support-ticket triage built with **Python, LangGraph, LangChain and FastAPI**. A supervisor classifies the ticket, a researcher finds knowledge-base steps, an analyst drafts the reply, and a reviewer checks safety — with **human-in-the-loop approval** for high-priority tickets.

> Learning/portfolio project by Karthick S. Runs with **no API key** (deterministic FakeLLM); plug in OpenAI/Ollama via environment variables. No employer code or data.

## Architecture

```mermaid
flowchart LR
    A[Ticket] --> B[Supervisor<br/>classify category/priority]
    B --> C[Researcher<br/>knowledge-base tools]
    C --> D[Analyst<br/>draft reply + SLA]
    D --> E[Reviewer<br/>safety/tone check]
    E -->|high priority / low confidence| F[Human approval]
    E -->|ok| G[Ready to send]
```

## Features
- **LangGraph StateGraph**: typed state (`TicketState`) passed node to node, each node returns a partial update
- **4 agents**: supervisor → researcher → analyst → reviewer
- **Human-in-the-loop**: high priority, low confidence, or failed review ⇒ `needs_human=true`
- **Tools**: knowledge-base search, SLA estimation (plain Python functions agents call)
- **FastAPI**: `POST /triage`, `GET /health`
- **No-key default**: FakeLLM for demo/tests; `LLM_PROVIDER=openai|ollama` for real models
- Tests + GitHub Actions CI + Docker

## Quick start
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
curl -X POST localhost:8000/triage -H "Content-Type: application/json" \
  -d '{"ticket":"URGENT outage, cannot login"}'
python -m pytest -q
```

## Learning notes (LangGraph in simple words)
- **State**: one shared dictionary every agent reads/writes (here: category, priority, findings, draft…)
- **Node**: one agent step = a Python function `state -> partial update`
- **Edge**: who runs next (`supervisor -> researcher -> ...`)
- **Graph**: nodes + edges compiled into a runnable workflow; LangGraph adds persistence, streaming, interrupts (pause for human approval) and retries on top
- **LangChain** = building blocks (models, tools, prompts); **LangGraph** = orchestration of multi-step/multi-agent flows with state
- **Human-in-the-loop**: pause before a risky action (sending a reply) and let a person approve/edit

## Tech stack
Python 3.12 · LangGraph · LangChain · FastAPI · Pydantic · pytest · Docker

## Roadmap
- [ ] Real LLM structured output for classification
- [ ] LangGraph checkpointer (pause/resume human approval)
- [ ] Vector-search knowledge base (RAG)
- [ ] Slack/email intake

MIT License.
