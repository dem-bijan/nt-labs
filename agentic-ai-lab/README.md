# Agentic AI Lab: multi-agent customer support (n8n, Ollama, MCP, vector memory)

Local support desk for two fictional customers, Fatima (A) and Ahmed (B). A Streamlit GUI posts
to an n8n workflow that validates the request, recalls the customer's own history through an MCP
tool, classifies the intent with a local Qwen model and routes it to an order agent, a knowledge
agent or a staff-review branch. Every service listens on 127.0.0.1.

## Layout

| Path | What it is |
|---|---|
| `mcp_server.py` | FastMCP server, 5 tools, Streamable HTTP at `http://127.0.0.1:3333/mcp` |
| `support/db.py` | SQLite schema (orders, turns with vectors, cases), isolation and idempotency |
| `support/policies.py` | Store rules for shipping, returns, damage |
| `support/embeddings.py` | `all-minilm` embeddings through Ollama `/api/embed` |
| `support/triage.py` | Assignment 2 fallback: frustration level and summary |
| `app.py` | Streamlit GUI (selector, Send, Replay same event, Test URL) |
| `workflow/customer_support_workflow.json` | Exported n8n workflow (import this) |
| `workflow/build_workflow.py` | Generator for the JSON above (prompts and wiring in one place) |
| `tests/test_support.py` | Unit tests (pytest), no Ollama or n8n needed |
| `tests/run_checks.py` | Assignment 1: the 8 checks end to end, writes `results/assignment1.md` |
| `tests/compare_recall.py` | Assignment 3: recent vs semantic vs summarized recall, with timings |
| `tests/fake_ollama.py` | Stand-in for Ollama, only to test the plumbing without a model |
| `docs/architecture.svg` | Architecture and tool permissions |
| `REPORT.md` | Technical report |

## Setup

Requirements: Python 3.12, Node.js 24.x with npm, Ollama.

```bash
# 1. Models
ollama serve                      # or start the Ollama app
ollama pull qwen3.5:2b
ollama pull all-minilm
ollama list                       # record both model IDs in REPORT.md

# 2. Python
python -m venv .venv
source .venv/bin/activate         # PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt

# 3. MCP server (terminal 1). Creates data/support.db with the two orders.
python mcp_server.py

# 4. n8n (terminal 2)
N8N_LISTEN_ADDRESS=127.0.0.1 N8N_DIAGNOSTICS_ENABLED=false npx n8n@2.50.18
```

In n8n (http://127.0.0.1:5678):

1. Create the local owner login.
2. Credentials > Add credential > **Ollama** with base URL `http://127.0.0.1:11434`.
3. Workflows > Import from file > `workflow/customer_support_workflow.json`.
4. Open the two **Ollama Model** nodes and pick your Ollama credential (credentials are not exported).
5. Publish (activate) the workflow for `/webhook/customer`, or use *Listen for test event* for `/webhook-test/customer`.

```bash
# 5. GUI (terminal 3)
python -m streamlit run app.py --server.address 127.0.0.1
```

## Tests

```bash
python -m pytest -q                                   # unit tests
python tests/run_checks.py --manage-mcp               # Assignment 1 (stop your own mcp_server.py first)
python tests/compare_recall.py                        # Assignment 3
```

`run_checks.py --manage-mcp` starts, restarts and stops `mcp_server.py` itself for checks 7 and 8.
Results go to `results/`. Database files and credentials are excluded from git.

## Sample request

```bash
curl -s -X POST http://127.0.0.1:5678/webhook/customer \
  -H 'content-type: application/json' \
  -d '{"customer":"A","event":"demo1","message":"Where is order A101?"}'
```
