# Agentic RAG System — Technical Architecture & Security Design

This document details the internal architecture, security boundary design, tool execution mechanics, and evaluation methodology of the **Agentic RAG System**.

---

## 1. System Overview & Core Philosophy

Traditional **Semantic Retrieval-Augmented Generation (RAG)** relies on a static pre-indexing pipeline:
1. Document ingestion and chunking into fixed passage sizes (e.g., 512 tokens).
2. Generating high-dimensional vector embeddings for each chunk via an embedding model.
3. Storing vector representations in a vector database (e.g., Pinecone, Qdrant, Chroma).
4. Query execution via single-shot cosine-similarity top-$K$ lookup, followed by optional reranking.

While effective for broad conceptual similarity, traditional RAG has fundamental drawbacks in software engineering and technical documentation contexts:
- **Exact-Match Blindness**: Vector embeddings blur precise timestamps (`03:47 UTC`), status codes (`ERR_CONN_REFUSED`), configuration flags, and exact function names.
- **Index Staleness**: Documents edited on disk require asynchronous re-chunking and re-embedding.
- **Single-Shot Context Window Limitations**: Fixed top-$K$ retrieval cannot dynamically chase cross-references between related files.

### The Agentic RAG Approach
This repository implements **Agentic RAG**, mirroring how human developers navigate codebases:
- The **live filesystem is the single source of truth**.
- An **LLM Agent** operates in an iterative reasoning loop with direct search and read tools (`list_files`, `grep`, `read_file`).
- The agent decides *what* to search, inspects matches, evaluates whether sufficient evidence exists, and gathers context iteratively before producing a structured response.

---

## 2. Architecture & Data Flow

```mermaid
graph TD
    User([User Query]) --> Interface[UI / CLI Layer]
    Interface --> AgentEngine[Pydantic AI Agent Engine]
    
    subgraph Iterative ReAct Loop
        AgentEngine -->|1. Reason & Choose Tool| Dispatcher{Tool Dispatcher}
        Dispatcher -->|list_files| ListTool[File Glob Tool]
        Dispatcher -->|grep| GrepTool[Ripgrep / Python Regex Tool]
        Dispatcher -->|read_file| ReadTool[Bounded File Reader]
        
        ListTool --> NotesDir[(notes/ Directory)]
        GrepTool --> NotesDir
        ReadTool --> NotesDir
        
        NotesDir -->|Lines / Excerpts| AgentEngine
        AgentEngine -->|2. Evaluate Context Sufficiency| Decision{Context Complete?}
        Decision -->|No: Chase references| AgentEngine
    end
    
    Decision -->|Yes| Schema[SearchAnswer Schema Validation]
    Schema --> Interface
    Interface --> User
```

### End-to-End Query Lifecycle

1. **Query Ingestion**: The user submits a query through the Streamlit web portal (`app.py`) or CLI script.
2. **Tool Selection**: The agent receives system instructions and available tool declarations. Based on the query, it formulates a regex search strategy.
3. **Execution & Observation**:
   - `grep`: Executes case-insensitive regular expression matching across `notes/*.md` using OS `ripgrep` or pure-Python regex. Returns line-numbered hits (`filename:line: content`).
   - `read_file`: Fetches explicit line ranges (`offset` to `offset + limit`) around hit targets.
4. **Iterative Reasoning**: The LLM inspects the returned text. If a document references another file or incident, the agent dynamically issues follow-up tool calls.
5. **Schema Validation & Output**: Upon gathering complete evidence, the agent populates a strict Pydantic model (`SearchAnswer`) containing plain-English explanations and structured citations (`file` and `quote`).

---

## 3. Toolset & Security Design

### Path Sandboxing & Security Boundaries
To prevent **directory traversal attacks** (e.g. `../../../../etc/passwd` or symlink escapes), all file access operations pass through a central path-validation function:

```python
def _safe_path(path: str) -> Path | None:
    """Resolve a user-supplied relative path against the NOTES_DIR root.
    Rejects any paths that escape the sandboxed directory.
    """
    target = (NOTES_DIR / path).resolve()
    if not target.is_relative_to(NOTES_DIR):
        return None
    return target
```

- **`Path.resolve()`**: Resolves all relative components (`..`), symlinks, and normalized segment boundaries into an absolute path.
- **`Path.is_relative_to(NOTES_DIR)`**: Validates that the resolved absolute path resides strictly inside `notes/`. Returns `None` if traversal is detected.

### Bounded Line Reading
To protect against context window bloat and Denial of Service (DoS) via huge file loads, `read_file()` enforces maximum offset and line limits:
- `READ_MAX_LINES = 200`
- Offset boundary checks (`offset >= 1`)
- Explicit UTF-8 decoding handling to reject non-text binary files.

---

## 4. Search Engines: Production vs. Pure Python Fallback

The codebase provides two modular search backends:

| Strategy | Engine | Pros | Cons | Usage |
| :--- | :--- | :--- | :--- | :--- |
| **`production_agent.py`** | OS `ripgrep` (`rg`) binary | Ultra-fast execution (~10ms), `--sortr=modified` sorting, `--no-config` isolation | Requires `ripgrep` installed on host OS | High-performance server/local deployments |
| **`production_agent_no_ripgrep.py`** | Python `re` standard library | Zero external dependencies, 100% portable across serverless/PaaS | Slower (~100-300ms for large files) | Cloud PaaS (Hugging Face Spaces, AWS Lambda, Render) |

---

## 5. Evaluation Methodology (LLM-as-a-Judge)

The evaluation harness in [`evaluate.py`](file:///f:/r_projects/Agentic_Rag/evaluate.py) provides deterministic quality metrics:

- **Benchmark Test Suite**: 5 standardized domain queries testing multi-hop reasoning, technical parameters, and incident investigation.
- **Correctness Scoring**: Compares agent output against expected answer signatures.
- **Latency & Citation Metrics**: Measures per-query execution time (ms) and counts cited source quotes.
- **Persistence**: Exports JSON benchmarks to `EVAL_RESULTS.json` for continuous regression testing.

---

## 6. Scaling & Production Strategy

For scaling the system beyond small-to-medium corpora:
1. **Response Caching**: Store exact query-answer pairs in Redis to bypass LLM tool loops for frequent questions.
2. **Hybrid Keyword + Vector Retrieval**: Add a lightweight vector index (e.g. LanceDB or DuckDB FTS) to handle broad conceptual queries while preserving `grep` for exact identifiers.
3. **Asynchronous Tool Execution**: Parallelize file read calls when the agent requests context from multiple files simultaneously.
