# Agentic RAG System — Knowledge Retrieval Agent

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Framework: Pydantic AI](https://img.shields.io/badge/Framework-Pydantic%20AI-green.svg)](https://ai.pydantic.dev/)

An open-source, production-ready **Agentic Retrieval-Augmented Generation (Agentic RAG)** system built with **Pydantic AI**. Instead of relying on static vector embeddings and pre-indexed chunk databases, this system uses an **LLM reasoning loop** to dynamically discover, search, read, and cite live documentation files on demand.

For an in-depth deep dive into design decisions, security boundaries, and comparison with traditional vector RAG, see **[Architecture & Security Guide](docs/architecture.md)**.

---

## Overview

### What the Project Does
The **Agentic RAG System** allows users to query technical knowledge bases, engineering runbooks, architecture decisions, and incident logs. The agent dynamically formulates search queries, inspects exact lines of document context, evaluates information sufficiency, and returns structured responses backed by verified source citations.

### Why Agentic RAG?
Traditional Semantic RAG pre-chunks documents into fixed-size passages and relies on vector cosine-similarity lookups. While effective for broad thematic queries, vector RAG suffers from:
- **Exact-Match Blindness**: Frequently fails on exact timestamps (`03:47 UTC`), status codes, or configuration parameters.
- **Index Staleness**: Requires re-chunking and re-embedding every time files change on disk.
- **Static Retrieval**: Cannot dynamically follow reference links across files.

Modern AI systems (e.g., Cursor, Claude Code, Aider) operate on **Agentic RAG**: treating the live filesystem as the single source of truth and empowering the LLM with native search and file-reading tools.

---

## Key Features

- 🧠 **Autonomous Agent Retrieval**: ReAct reasoning loop that plans tool execution based on observation feedback.
- ⚡ **Ripgrep & Pure-Python Fallback**: Fast native `ripgrep` (`rg`) integration with pure-Python regex fallback for serverless cloud environments.
- 🎯 **Exact Context Reading**: Bounded offset/limit file reading (`read_file`) to keep token consumption optimal.
- 📄 **Structured Pydantic Outputs**: Schema-enforced responses (`SearchAnswer`, `Citation`) ensuring machine-readable JSON output.
- 🛡️ **Path Sandboxing**: Strict security boundary checks (`_safe_path`) preventing directory traversal attacks.
- 💻 **Streamlit Web Portal**: Clean interactive dashboard for document Q&A and history management.
- 📊 **LLM-as-a-Judge Evaluation**: Automated evaluation harness (`evaluate.py`) for quality and latency benchmarking.

---

## Architecture Overview

```mermaid
graph TD
    User([User Query]) --> Streamlit[Streamlit UI app.py]
    Streamlit <--> SQLite[(SQLite Storage)]
    Streamlit --> Agent[Pydantic AI Agent]
    
    subgraph Iterative Reasoning Loop
        Agent -->|1. Reason & Choose Tool| Dispatcher{Tool Dispatcher}
        Dispatcher -->|list_files| ListTool[File Glob Tool]
        Dispatcher -->|grep| GrepTool[Ripgrep / Python Regex Tool]
        Dispatcher -->|read_file| ReadTool[Bounded File Reader]
        
        ListTool --> Notes[(notes/ Directory)]
        GrepTool --> Notes
        ReadTool --> Notes
        
        Notes -->|Matches & Lines| Agent
    end
    
    Agent -->|2. Validate Schema| SearchAnswer[SearchAnswer Schema]
    SearchAnswer --> Streamlit
    Streamlit --> User
```

*For detailed architectural explanations and retrieval lifecycle diagrams, see **[docs/architecture.md](docs/architecture.md)**.*

---

## Technology Stack

- **Language**: Python 3.12+
- **Agent Framework**: [Pydantic AI](https://ai.pydantic.dev/) (`pydantic-ai`)
- **Data Validation**: [Pydantic v2](https://docs.pydantic.dev/)
- **LLM Provider**: OpenAI (`gpt-4.1-nano`, `gpt-4o`) & Groq API (`llama-3.3-70b-versatile`)
- **Search Execution**: `ripgrep` (`rg` CLI) & Python `re` regex engine
- **UI Framework**: [Streamlit](https://streamlit.io/)
- **State & Persistence**: SQLite (`sqlite3`)

---

## Project Structure

```
Agentic_Rag/
├── docs/                         # In-depth architectural & security documentation
│   └── architecture.md           # Core architecture & security specification
├── examples/                     # Step-by-step tutorial & demo scripts
│   ├── build_tools.py            # Primitive tool construction
│   ├── import_tools.py           # Tool integration testing
│   ├── basic_agent.py            # Basic Pydantic AI agent demo
│   ├── streaming_agent.py        # Real-time event streaming demo
│   └── structured_agent.py       # Pydantic schema validation demo
├── notes/                        # Corpus of engineering documentation
│   ├── 01-engineering-handbook.md
│   ├── 02-billing-runbook.md
│   ├── 03-incident-2024-q3.md
│   ├── 04-architecture-decisions.md
│   └── ...
├── utils/                        # Core search tools & streaming formatting
│   ├── tools.py                  # Canonical search tool definitions
│   └── streaming.py              # Event formatting helpers
├── app.py                        # Streamlit web interface & SQLite persistence
├── production_agent.py           # Production agent with OS ripgrep acceleration
├── production_agent_no_ripgrep.py # Production agent with pure Python fallback
├── tools_pure_python.py          # Pure Python search implementation
├── evaluate.py                   # LLM-as-a-Judge benchmark suite
├── .env.example                  # Environment configuration template
├── .gitignore                    # Comprehensive git exclusions file
├── CONTRIBUTING.md               # Open-source contribution guidelines
├── LICENSE                       # MIT License
└── requirements.txt              # Dependency specifications
```

---

## Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/agentic-rag-system.git
cd agentic-rag-system
```

### 2. Set Up Virtual Environment
```bash
# macOS / Linux:
python3 -m venv .venv
source .venv/bin/activate

# Windows:
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and supply your API key:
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

### Interactive Web Dashboard (Streamlit)
Launch the web interface:
```bash
streamlit run app.py
```
Open `http://localhost:8501` in your browser.

### Production Agent CLI
Run the production agent directly:
```bash
# With OS ripgrep acceleration:
python production_agent.py

# Portable pure-Python mode:
python production_agent_no_ripgrep.py
```

### Running Tutorial & Step-by-Step Examples
Explore step-by-step agent capabilities:
```bash
# Basic agent execution:
python examples/basic_agent.py

# Live event streaming:
python examples/streaming_agent.py

# Schema-enforced structured output:
python examples/structured_agent.py
```

### Running Automated Evaluation Suite
Benchmark accuracy and latency across test cases:
```bash
python evaluate.py
```

---

## Security Design

- **Path Traversal Sandboxing**: All file paths are sanitized via `_safe_path()` using `Path.resolve()` and `Path.is_relative_to(NOTES_DIR)` to prevent unauthorized directory traversal.
- **Bounded Line Fetching**: Line reads are capped (`READ_MAX_LINES = 200`) to prevent context window overflow or memory spikes.
- **Read-Only Scope**: Tools are strictly restricted to reading markdown files inside the designated documentation root.

---

## Evaluation Benchmark

The project includes an automated evaluation harness ([`evaluate.py`](file:///f:/r_projects/Agentic_Rag/evaluate.py)) that measures answer correctness and latency over standard test cases:

```bash
python evaluate.py
```

Results are saved to `EVAL_RESULTS.json` for continuous regression testing.

---

## Limitations & Future Enhancements

### Limitations
- **Token Overhead**: Multi-turn tool calling consumes 3x–10x more tokens than single-shot RAG.
- **Exact Keyword Dependency**: Regex searching can miss conceptual matches if the document uses different terminology (mitigated by query expansion).

### Roadmap Improvements
- [ ] **Hybrid Vector + Keyword Search**: Combine LanceDB / DuckDB FTS with `grep` for unified semantic and keyword matching.
- [ ] **Conversational Multi-Turn State**: Pass Pydantic AI `message_history` across web chat sessions.
- [ ] **Async Tool Parallelization**: Concurrently read multiple files when requested by the agent.

---

## Demo

*(Insert screenshots or GIF demonstration of the Streamlit Web Application here)*

---

## Contributing

Contributions are welcome! Please review [CONTRIBUTING.md](CONTRIBUTING.md) for details on code style, safety checks, and pull request workflows.

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
