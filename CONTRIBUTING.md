# Contributing to Agentic RAG System

Thank you for your interest in contributing to the **Agentic RAG System** project! We welcome contributions from developers, AI researchers, and open-source enthusiasts.

## How to Contribute

### 1. Reporting Issues
If you encounter a bug, security vulnerability, or unexpected behavior:
- Check existing GitHub issues to avoid duplicates.
- Open a new issue with a clear title, description, steps to reproduce, and environment details (Python version, OS, LLM provider).

### 2. Suggesting Enhancements
Feature requests are welcome! When proposing a new retrieval tool, workflow improvement, or UI feature:
- Clearly describe the feature and its rationale.
- Explain how it fits into the Agentic RAG paradigm vs traditional vector retrieval.

### 3. Submitting Pull Requests
1. **Fork the Repository**: Create your own branch from `main`.
2. **Setup Environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Make Changes**: Follow clean Python code standards (PEP 8), add type hints, and write descriptive docstrings.
4. **Test Your Code**: Verify scripts run cleanly and execute `python evaluate.py` to ensure retrieval scoring is maintained or improved.
5. **Create a Pull Request**: Provide a detailed description of your changes and reference relevant issues.

## Code Guidelines
- Follow [PEP 8](https://peps.python.org/pep-0008/) naming and formatting standards.
- Maintain path-sandboxing security guarantees (`_safe_path` checks for file operations).
- Keep tool signatures typed and documented so Pydantic AI can serialize schemas accurately.

## License
By contributing, you agree that your contributions will be licensed under the project's [MIT License](LICENSE).
