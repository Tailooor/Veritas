# Veritas — The Regulatory Compliance Agent

**Veritas** is an agentic-AI application built with [Pydantic AI](https://github.com/pydantic/pydantic-ai) that automates regulatory compliance audits on legal documents (Privacy Policies, Terms of Service, Employee Handbooks, etc.). Instead of paying thousands for manual legal reviews, businesses can run a structured, multi-agent pipeline that parses clauses, researches up-to-date regulations, and pinpoints compliance gaps with citations and suggested rewrites.

> This project implements the architecture from `outlines.md` and leverages the provider patterns, retry logic, and thinking capabilities documented in `llms-full.md`.

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Supported LLM Providers & Models](#supported-llm-providers--models)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Running the Application](#running-the-application)
   - [CLI](#cli)
   - [FastAPI Server](#fastapi-server)
6. [Human-in-the-Loop (HITL)](#human-in-the-loop-hitl)
7. [Advanced Features](#advanced-features)
   - [HTTP Retries with Tenacity](#http-retries-with-tenacity)
   - [Thinking / Reasoning Models](#thinking--reasoning-models)
8. [Project Structure](#project-structure)
9. [Extending Veritas](#extending-veritas)

---

## Architecture Overview

Veritas is **not** a single prompt. It is a specialised, schema-enforced multi-agent pipeline where each agent has strict Pydantic input/output models:

| # | Agent | Role | Output Schema |
|---|-------|------|---------------|
| 1 | **Document Parser** | Breaks a document into distinct clauses | `DocumentParseResult` |
| 2 | **Legal Researcher** | Discovers applicable regulations for a region & sector | `LegalResearchResult` |
| 3 | **Gap Analyzer** | Cross-references clauses vs. regulations and scores risk | `ComplianceReport` |

Each agent runs asynchronously via Pydantic AI's `Agent.run(...)`, producing typed, verifiable data rather than free-form text.

---

## Supported LLM Providers & Models

Veritas is designed to work with **most modern LLM frontiers**. You select a model via the `<provider>:<model>` shorthand in your `.env` file (see [Configuration](#configuration)).

| Provider | Example Model String | Notes |
|----------|---------------------|-------|
| **OpenAI** | `openai:gpt-4o` | Default. Also supports `gpt-5.2`, `gpt-5`, etc. |
| **Anthropic** | `anthropic:claude-3-5-sonnet-latest` | Supports thinking (adaptive & extended). |
| **Google** | `google:gemini-2.5-flash` | Native document, image, audio, video input. |
| **xAI** | `xai:grok-4-fast` | Native reasoning models. |
| **Mistral** | `mistral:mistral-large-latest` | |
| **Groq** | `groq:llama-3.3-70b-versatile` | Ultra-fast inference. |
| **Cohere** | `cohere:command-r-plus` | |
| **OpenRouter** | `openrouter:openai/gpt-5.2` | OpenAI-compatible aggregation. |
| **AWS Bedrock** | `bedrock:us.anthropic.claude-sonnet-4-5-20250929-v1:0` | Uses boto3; retries via botocore Config. |
| **Hugging Face** | `huggingface:meta-llama/Meta-Llama-3-70B-Instruct` | Dedicated endpoints or Inference API. |

> See `.env.example` for a full list of model strings and the API keys each provider requires.

---

## Installation

We use **[`uv`](https://github.com/astral/uv)** for Python environment and dependency management. `uv` is extremely fast, PEP 621 compliant, and fully replaces `pip` + `venv` workflows.

### 1. Install `uv` (if you haven't already)

```bash
# On macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Clone / enter the project

```bash
cd Veritas
```

### 3. Create a virtual environment & install dependencies

```bash
# Using uv (recommended)
uv venv
uv pip install -e ".[all]"

# Or install only the provider you need, e.g.:
# uv pip install -e ".[openai,anthropic]"
```

> **Pip with uv:** If you prefer the familiar `pip` interface, `uv` provides a drop-in replacement that is **10-100× faster**:
> ```bash
> uv pip install -e ".[all]"
> ```
> This is equivalent to `pip install -e ".[all]"` but uses uv's resolver and cache under the hood.

### 4. (Optional) Install `duckduckgo-search` for live web research

The Legal Researcher can search DuckDuckGo out of the box (no API key), but you need the package installed. It is already listed in `pyproject.toml` dependencies, so the step above covers it.

---

## Configuration

Copy the example environment file and fill in your API keys:

```bash
cp .env.example .env
```

Edit `.env`:

```dotenv
# ------------------------------------------------------------------
# 1. Pick your model
# ------------------------------------------------------------------
LLM_MODEL=openai:gpt-4o
# LLM_MODEL=anthropic:claude-3-5-sonnet-latest
# LLM_MODEL=google:gemini-2.5-flash
# LLM_MODEL=xai:grok-4-fast
# ... etc

# ------------------------------------------------------------------
# 2. Enable smart retries (optional)
# ------------------------------------------------------------------
USE_RETRIES=false

# ------------------------------------------------------------------
# 3. Add API keys for the providers you use
# ------------------------------------------------------------------
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...
XAI_API_KEY=...
MISTRAL_API_KEY=...
GROQ_API_KEY=...
COHERE_API_KEY=...
OPENROUTER_API_KEY=...
BEDROCK_ACCESS_KEY=AKIA...
BEDROCK_SECRET_KEY=...
HF_TOKEN=hf_...
```

> **Security note:** `.env` is ignored by Git (add it to `.gitignore`). Never commit secrets.

---

## Running the Application

### CLI

The fastest way to test Veritas is via the command line:

```bash
# Run with uv
uv run veritas --document policy.md --region "European Union" --sector "Fintech" --size "Startup"

# Or, if the virtual environment is activated:
veritas --document policy.md --region "United States" --sector "Healthcare" --size "Enterprise" -o report.json
```

Arguments:
- `--document, -d` — Path to the text/markdown file to audit.
- `--region, -r` — Regulatory region (default: `European Union`).
- `--sector, -s` — Industry sector (default: `General`).
- `--size` — Company size (default: `Small`).
- `--output, -o` — Optional JSON file to write the structured report.

### FastAPI Server

Veritas ships with a lightweight FastAPI backend so a JavaScript frontend (or any HTTP client) can consume the audit pipeline.

```bash
# Run with uv
uv run uvicorn veritas.api:app --reload --port 8000

# Or, if the virtual environment is activated:
uvicorn veritas.api:app --reload --port 8000
```

**Endpoint:**

```bash
POST /api/audit
Content-Type: application/json

{
  "document_text": "...",
  "company_profile": {"size": "SMB", "sector": "E-commerce"},
  "region": "European Union"
}
```

**Response:** a JSON-serialised `ComplianceReport` containing:
- `overall_score` — percentage of compliant clauses (0–100)
- `gaps` — list of `ComplianceGap` objects with citations and rewrites
- `summary` — executive summary

A future frontend can build on this:
- **Drag-and-drop document upload** → send text to `/api/audit`
- **Compliance Score Dashboard** → visualise `overall_score`
- **Side-by-side diff view** → show `original_text` vs. `suggested_rewrite`
- **HITL approval** → POST edited rewrites back to the server before finalising

---

## Human-in-the-Loop (HITL)

Enterprise AI systems must leave final authority to humans. The Veritas backend is designed to support HITL workflows:

1. The **Gap Analyzer** generates a `suggested_rewrite` for every non-compliant clause.
2. A frontend presents the rewrite alongside the original.
3. A human supervisor edits the rewrite and clicks **Approve**.
4. The approved text becomes the official amendment.

Because every intermediate step is typed with Pydantic models, you can store drafts, diffs, and approvals in a database with full schema safety.

---

## Advanced Features

### HTTP Retries with Tenacity

When `USE_RETRIES=true` in `.env`, Veritas constructs an `AsyncTenacityTransport` (as documented in llms-full.md) that:

- Respects `Retry-After` headers from rate-limit responses
- Falls back to exponential backoff
- Retries on `HTTPStatusError`, `ConnectionError`, and transient 5xx codes
- Stops after 5 attempts

This works out of the box for OpenAI, Anthropic, Google, xAI, Mistral, Groq, Cohere, OpenRouter, and Hugging Face providers.

> **AWS Bedrock** uses boto3 rather than httpx; configure its retries via `botocore.config.Config(retries={'max_attempts': 5, 'mode': 'adaptive'})`.

### Thinking / Reasoning Models

If you select a reasoning-capable model (e.g., `anthropic:claude-opus-4-7`, `openai:gpt-5.2`, `xai:grok-4-fast-reasoning`), Pydantic AI automatically maps the unified `thinking` setting to each provider's native format.

You can enable thinking in an agent by updating its `model_settings`:

```python
from pydantic_ai import Agent
from pydantic_ai.capabilities import Thinking

agent = Agent(
    model="anthropic:claude-opus-4-7",
    capabilities=[Thinking(effort="high")],
)
```

Refer to `llms-full.md` for the full provider-specific translation table.

---

## Project Structure

```
Veritas/
├── .env.example              # API keys & model selection template
├── pyproject.toml            # uv-compatible project metadata & dependencies
├── README.md                 # This file
└── src/
    └── veritas/
        ├── __init__.py
        ├── config.py         # Pydantic-settings based configuration
        ├── models.py         # Typed schemas for all agents
        ├── providers.py      # Multi-provider factory with optional retries
        ├── pipeline.py       # Orchestrates Parser → Researcher → Analyzer
        ├── api.py            # FastAPI application
        ├── cli.py            # Command-line interface
        └── agents/
            ├── __init__.py
            ├── parser.py     # Agent 1: Document Parser
            ├── researcher.py # Agent 2: Legal Researcher (with DuckDuckGo tool)
            └── analyzer.py   # Agent 3: Gap Analyzer
```

---

## Extending Veritas

### Adding a new provider

1. Install the provider's Python client (e.g., `uv pip install cohere`).
2. Add its API key to `.env`.
3. If you need retry support, wire the provider explicitly in `src/veritas/providers.py` (see the existing `OpenAIProvider`, `AnthropicProvider`, etc. examples).
4. Set `LLM_MODEL=<provider>:<model>` in `.env`.

### Adding a new agent

1. Define its `result_type` in `src/veritas/models.py`.
2. Create the agent in `src/veritas/agents/<name>.py`.
3. Import and invoke it inside `src/veritas/pipeline.py`.

### Adding a real vector database for RAG

The current Legal Researcher uses live DuckDuckGo search. For production scale, replace the `search_regulations` tool with:
- A vector DB (Chroma, Pinecone, Weaviate) loaded with embeddings of legal corpora
- A retriever that fetches the top-k relevant chunks
- A re-ranker for citation accuracy

Because Pydantic AI agents accept arbitrary async Python functions as tools, swapping the search backend is seamless.

---

## License

MIT — see `LICENSE` (to be added) for details.

## Acknowledgements

- Built with [Pydantic AI](https://github.com/pydantic/pydantic-ai)
- Dependency & environment management by [uv](https://github.com/astral/uv)
