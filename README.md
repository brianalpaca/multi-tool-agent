# Multi-Tool AI Agent

**GitHub:** [github.com/brianalpaca/multi-tool-agent](https://github.com/brianalpaca/multi-tool-agent)

Agentic loop built on Claude's native tool use API. Agent reasons, calls tools, processes results, and iterates until the task is complete — no LangChain, no orchestration framework overhead.

## Architecture

```
User Query
    │
    ▼
┌─────────────────────────────────────┐
│           Agentic Loop              │
│                                     │
│  Claude (claude-sonnet-4-6)         │
│       │                             │
│       ├── tool_use → calculator     │
│       ├── tool_use → web_search     │
│       ├── tool_use → summarize      │
│       └── tool_use → get_time       │
│       │                             │
│  Tool results fed back → re-reason  │
└─────────────────────────────────────┘
    │
    ▼
FastAPI REST endpoint (/query)
```

## Tools

| Tool | Description |
|---|---|
| `calculator` | Safe math eval — no exec, no builtins |
| `get_current_time` | UTC timestamp |
| `web_search_mock` | Placeholder wired to real search API |
| `summarize_text` | Bullet-point text summarizer |

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here
```

## Run

**CLI (direct agent loop):**
```bash
python -m src.agent
```

**REST API:**
```bash
uvicorn src.api:app --reload
# POST http://localhost:8000/query
# {"message": "What is sqrt(1764) plus 2^8?"}
```

## Test

```bash
pytest tests/ -v
```

## Key Design Decisions

- **Native tool use, not framework** — direct Anthropic SDK calls so the tool-calling contract is explicit and debuggable
- **Agentic loop** — agent keeps calling tools until `stop_reason == "end_turn"` with no pending tool calls; handles multi-step reasoning automatically
- **Safe eval** — calculator uses a whitelist of `math` module functions, no `__builtins__`, no arbitrary code exec
- **FastAPI wrapper** — same agent logic, exposed as REST so it can be called from any frontend or downstream service

## Interview Talking Points

- Explain the difference between a single-turn completion and an agentic loop (tool_use → tool_result → re-completion cycle)
- Why native tool use over LangChain: fewer abstractions, full control over the message array, easier to debug
- How you'd extend this: add memory (conversation history), add a real search API, add rate limiting on the FastAPI layer
