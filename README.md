# Agentic RAG System — Knowledge Retrieval Agent

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Framework: Pydantic AI](https://img.shields.io/badge/Framework-Pydantic%20AI-green.svg)](https://ai.pydantic.dev/)

An open-source, production-grade **Agentic Retrieval-Augmented Generation (Agentic RAG)** system built with **Pydantic AI**. Instead of relying on traditional vector embeddings and pre-indexed chunk databases, this system uses an **LLM reasoning loop** to dynamically discover, search, read, and cite live documentation files on demand.

---

## Overview

### What the Project Does
The **Agentic RAG System** allows users to ask complex questions over a corpus of engineering notes, runbooks, architecture decisions, and incident logs. The agent dynamically decides *how* to search the filesystem, inspects exact lines of context, evaluates answer sufficiency, and returns structured responses backed by verified source citations.

### Traditional RAG vs. Agentic RAG: The Paradigm Shift
Traditional Semantic RAG pre-chunks documents into fixed-size passages, generates vector embeddings, and performs a single-shot cosine-similarity lookup. While efficient for broad semantic queries, vector RAG often fails on:
- **Exact identifiers & symbols**: Timestamps (e.g., `03:47 UTC`), status codes, model numbers, or function names.
- **Multi-hop reasoning**: Questions that require connecting facts spread across multiple files.
- **Index staleness**: Vector databases require continuous re-embedding whenever documents change on disk.

Modern coding agents (e.g., Cursor, Claude Code, Aider) operate on an **Agentic RAG** pattern: the filesystem is the live source of truth, and the agent uses native search tools (`list_files`, `grep`, `read_file`) to dynamically explore context iteratively.

### Key Capabilities
- **LLM Reasoning & Tool Calling**: Leverages Pydantic AI agent graph loops for autonomous tool invocation.
- **Live Search**: Searches raw markdown documents directly without pre-indexing vector databases.
- **Exact Context Retrieval**: Reads specific, bounded line ranges (`read_file`) around search hits.
- **Structured Citation Output**: Generates validated Pydantic models containing explicit plain-English answers alongside `file` and `quote` citations.

---

## Key Features

- **Autonomous Agent Retrieval**: ReAct reasoning loop that plans search steps based on observation feedback.
- **Dynamic Tool Selection**: Chooses between file listing, keyword/regex searching, and line-slice reading.
- **File Discovery**: Glob-based file listing to discover workspace documentation structure.
- **Fast Regex & Ripgrep Search**: Native OS `ripgrep` (`rg`) integration with pure-Python regex fallback.
- **Context-Aware File Reading**: Bounded offset/limit file reading to keep token consumption optimal.
- **Structured Pydantic Outputs**: Schema-enforced responses (`SearchAnswer`, `Citation`) ensuring machine-readable JSON output.
- **Citation Verification**: Every claim is linked to specific source files and quotes.
- **Secure Filesystem Access**: Strict sandboxing preventing path-traversal attacks outside the documentation root.
- **Interactive Streamlit Web UI**: User-friendly chat interface for document Q&A.
- **SQLite Persistence**: Stores session message history and user interactions in a local database.

---

## Architecture

The system follows a closed-loop reasoning architecture where the agent interacts with filesystem tools until sufficient context is gathered to answer the user query.

```mermaid
graph TD
    User([User / Browser])
    User --> Streamlit[Streamlit Web UI app.py]
    Streamlit <--> SQLite[(SQLite: conversations.db)]
    Streamlit --> Agent[Pydantic AI Agent]
    
    subgraph Iterative Tool Loop
        Agent -->|1. Select Tool| ToolDispatcher{Tool Dispatcher}
        ToolDispatcher -->|list_files| ListTool[File Glob Tool]
        ToolDispatcher -->|grep| GrepTool[Ripgrep / Python Regex Tool]
        ToolDispatcher -->|read_file| ReadTool[Bounded File Reader]
        
        ListTool --> Filesystem[(Documentation Notes)]
        GrepTool --> Filesystem
        ReadTool --> Filesystem
        
        Filesystem -->|Line Matches & Raw Text| Agent
    end
    
    Agent -->|2. Synthesize Structured Output| Schema[SearchAnswer Schema]
    Schema --> Streamlit
    Streamlit --> User
```

---

## How It Works

The end-to-end execution lifecycle proceeds through 7 deterministic steps:

1. **User Submits Query**: The user inputs a question (e.g., *"Why does our nightly deploy job run at 03:47 UTC specifically?"*) via the CLI or Streamlit UI.
2. **Agent Analyzes Request**: The Pydantic AI agent evaluates the query against system instructions and available tool schemas.
3. **Agent Selects Retrieval Tools**: The LLM decides to call `grep(pattern="03:47|deploy")` to locate references across documentation files.
4. **Tools Search Documentation**: The `grep` tool executes (using `ripgrep` or regex) over `notes/*.md` and returns file names and line numbers.
5. **Agent Reads Required Context**: To obtain full surrounding details, the agent issues a `read_file("02-billing-runbook.md", offset=40, limit=20)` request.
6. **LLM Generates Final Answer**: Armed with exact context, the LLM constructs the answer adhering to the structured `SearchAnswer` Pydantic model.
7. **Response with Citations Displayed**: The answer and verified citations are rendered in the Streamlit UI or printed to stdout.

---

## Traditional RAG vs. Agentic RAG

| Dimension | Traditional Semantic RAG | Agentic RAG (This Repository) |
| :--- | :--- | :--- |
| **Retrieval Engine** | Vector Embeddings + Cosine Similarity | LLM Tool Calling (`grep`, `list_files`, `read_file`) |
| **Storage Layer** | External Vector DB (Pinecone, Chroma, Qdrant) | Live Filesystem (`notes/` directory) |
| **Retrieval Strategy** | Single-shot Top-K chunk retrieval | Iterative multi-turn exploration loop |
| **Exact Symbol Accuracy** | Weak (embeddings blur specific numbers/code symbols) | High (Regex & ripgrep match exact strings) |
| **Multi-hop Reasoning** | Struggles without complex multi-query pipelines | Natural (Agent follows reference trails across files) |
| **Index Freshness** | Snapshot index (requires re-embedding on edit) | Always live (searches current file state on disk) |
| **Token Cost & Latency** | Low cost (< 2s) | Higher token cost (5 - 15s due to multi-turn loop) |

---

## Technology Stack

- **Core Language**: Python 3.12+
- **Agent Framework**: [Pydantic AI](https://ai.pydantic.dev/) (`pydantic-ai`)
- **Data Validation & Schemas**: [Pydantic v2](https://docs.pydantic.dev/)
- **LLM Integrations**: OpenAI models (`gpt-4.1-nano`, `gpt-4o`) & Groq API (`llama-3.3-70b-versatile`)
- **Search Execution**: `ripgrep` (`rg` CLI binary) with fallback to Python standard library `re` regex engine
- **Web Interface**: [Streamlit](https://streamlit.io/)
- **Database & State**: SQLite (`sqlite3`) for persistent conversation history
- **Async Runtime**: `nest_asyncio`

---

## Project Structure

```
Agentic_Rag/
├── notes/                        # Corpus of internal markdown documentation
│   ├── 01-engineering-handbook.md
│   ├── 02-billing-runbook.md
│   ├── 03-incident-2024-q3.md
│   ├── 04-architecture-decisions.md
│   ├── 05-onboarding-guide.md
│   ├── 06-customer-support-playbook.md
│   ├── 07-data-pipeline-docs.md
│   └── 08-security-policies.md
├── utils/                        # Reusable agent utilities
│   ├── tools.py                  # Core search & read tool implementations
│   └── streaming.py              # Live event formatting helpers
├── docs/                         # Conceptual guides & design comparisons
│   ├── agentic-rag-vs-semantic-rag.md
│   └── python-patterns.md
├── app.py                        # Streamlit web application & SQLite session store
├── 1-build-tools.py              # Tutorial 1: Building primitive search functions
├── 2-import-tools.py             # Tutorial 2: Testing search tool execution
├── 3-basic-agent.py              # Tutorial 3: Minimal Pydantic AI agent implementation
├── 4-streaming-steps.py          # Tutorial 4: Live step-by-step tool execution streaming
├── 5-structured-output.py        # Tutorial 5: Enforcing Pydantic schemas & citations
├── 6-production.py               # Production agent with OS ripgrep acceleration
├── 6-production-no-ripgrep.py    # Production agent with pure Python fallback
├── evaluate.py                   # Automated LLM-as-a-Judge benchmark suite
├── .env.example                  # Environment configuration template
├── .gitignore                    # Comprehensive git exclusions file
├── CONTRIBUTING.md               # Contribution guidelines
├── LICENSE                       # MIT Open Source License
└── requirements.txt              # Project Python dependencies
```

---

## Installation

### Prerequisites
- Python 3.12 or higher
- Optional: `ripgrep` CLI binary ([Install Guide](https://github.com/BurntSushi/ripgrep#installation))

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/agentic-rag-system.git
cd agentic-rag-system
```

### 2. Create and Activate a Virtual Environment
```bash
# On macOS/Linux:
python3 -m venv .venv
source .venv/bin/activate

# On Windows:
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and set your API keys:
```bash
cp .env.example .env
```

Edit `.env`:
```ini
OPENAI_API_KEY=your_openai_api_key_here
AGENT_MODEL=openai:gpt-4.1-nano
```

---

## Running the Project

### Basic Agent Script
Run a simple agent query against the documentation:
```bash
python 3-basic-agent.py
```

### Live Step Streaming
Watch the agent's intermediate tool calls in real time:
```bash
python 4-streaming-steps.py
```

### Production Agent Run
Execute the production agent with `ripgrep` acceleration and citation validation:
```bash
python 6-production.py
```

### Streamlit Web Application
Launch the interactive web portal:
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

### Run Automated Evaluation Suite
Benchmark retrieval accuracy and latency across test cases:
```bash
python evaluate.py
```

---

## Security Features

- **Path Traversal Prevention**: Custom `_safe_path()` helper resolves relative paths and enforces strict containment within `notes/` using `Path.is_relative_to()`. Rejects malicious inputs like `../../etc/passwd`.
- **Safe File Resolution**: Validates path existence, ensures target is a file (not directory or symlink), and enforces UTF-8 encoding.
- **Bounded File Reading**: `read_file()` enforces max limit constraints (`READ_MAX_LINES = 200`) and offset limits to prevent memory overflow or token exhaustion attacks.
- **Controlled Tool Scope**: Tools only have read-only access to specified documentation directories.

---

## Evaluation

The project includes an evaluation framework ([`evaluate.py`](file:///f:/r_projects/Agentic_Rag/evaluate.py)) to test agent performance:

- **Retrieval Accuracy**: Measures keyword and context precision against benchmark ground-truth expectations.
- **Response Quality**: Verifies structured Pydantic citation generation for every answer.
- **Latency Benchmarking**: Tracks per-query execution latency in milliseconds and saves results to `EVAL_RESULTS.json`.

Run evaluations with:
```bash
python evaluate.py
```

---

## Limitations

- **Higher Token Consumption**: Iterative agent loops perform multiple LLM calls per query, consuming 3x–10x more tokens than single-shot RAG.
- **Keyword Dependency**: Pure regex/ripgrep retrieval can miss matches if query phrasing differs significantly from document wording (unless query expansion is used).
- **Session Memory Scope**: Streamlit interface currently executes queries independently per request; persistent multi-turn history is logged to SQLite but requires explicit message history passing for conversational memory.
- **API Key Required**: Requires an active API key from OpenAI or Groq.

---

## Future Improvements

- [ ] **Hybrid Retrieval**: Combine `ripgrep` keyword matching with lightweight vector retrieval (LanceDB/DuckDB FTS).
- [ ] **Conversational Memory**: Pass Pydantic AI `message_history` in Streamlit for seamless multi-turn follow-up queries.
- [ ] **Real-time UI Streaming**: Connect `agent.iter()` to Streamlit UI to render live tool steps in collapsible expanders.
- [ ] **Query Expansion**: Implement automated LLM query expansion to generate regex variants for technical synonyms.
- [ ] **Docker Containerization**: Add a `Dockerfile` and `docker-compose.yml` for simplified deployment.

---

## Demo

*(Add screenshots or GIF demonstration of the Streamlit Web Application here)*

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
