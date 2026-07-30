"""Pure Python tools (no ripgrep, deployable everywhere)"""
import re
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)
NOTES_DIR = (Path(__file__).parent / "notes").resolve()

def _safe_path(path: str) -> Optional[Path]:
    target = (NOTES_DIR / path).resolve()
    if not target.is_relative_to(NOTES_DIR):
        return None
    return target

def list_files(pattern: str = "*.md") -> str:
    """List files matching pattern."""
    logger.info(f"list_files(pattern={pattern!r})")
    try:
        files = sorted(str(p.relative_to(NOTES_DIR)) 
                      for p in NOTES_DIR.glob(pattern) if p.is_file())
    except ValueError as e:
        return f"Error: invalid glob pattern {pattern!r}: {e}"
    if not files:
        return f"No files matched pattern: {pattern}"
    return "\n".join(files)

def grep(pattern: str, max_results: int = 30, context: int = 0) -> str:
    """Search with Python regex (no ripgrep)."""
    logger.info(f"grep(pattern={pattern!r}, max_results={max_results})")
    
    if max_results < 1:
        return "Error: max_results must be 1 or greater."
    if context < 0:
        return "Error: context must be 0 or greater."
    
    try:
        rx = re.compile(pattern, re.IGNORECASE)
    except re.error as e:
        return f"Error: invalid regex {pattern!r}: {e}"
    
    results = []
    try:
        for file_path in sorted(NOTES_DIR.glob("**/*.md")):
            if len(results) >= max_results:
                break
            lines = file_path.read_text(encoding="utf-8").splitlines()
            for i, line in enumerate(lines, 1):
                if rx.search(line):
                    rel_path = file_path.relative_to(NOTES_DIR)
                    if context > 0:
                        start = max(0, i - context - 1)
                        end = min(len(lines), i + context)
                        context_lines = "\n".join(f"  {lines[j]}" for j in range(start, end))
                        results.append(f"{rel_path}:{i}:\n{context_lines}")
                    else:
                        results.append(f"{rel_path}:{i}: {line.strip()}")
                    if len(results) >= max_results:
                        break
    except Exception as e:
        return f"Error reading files: {e}"
    
    if not results:
        return f"No matches found for pattern: {pattern}"
    if len(results) > max_results:
        results = results[:max_results]
        results.append(f"... truncated to {max_results} matches")
    return "\n".join(results)

def read_file(path: str, offset: int = 1, limit: int = 200) -> str:
    """Read bounded line range from file."""
    logger.info(f"read_file(path={path!r}, offset={offset}, limit={limit})")
    
    safe = _safe_path(path)
    if safe is None:
        return f"Error: path {path!r} is outside notes directory."
    if not safe.exists():
        return f"Error: file not found: {path}"
    if not safe.is_file():
        return f"Error: {path} is not a file."
    if offset < 1:
        return "Error: offset must be 1 or greater."
    if limit < 1:
        return "Error: limit must be 1 or greater."
    if limit > 200:
        return "Error: limit must be 200 lines or fewer."
    
    try:
        lines = safe.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        return f"Error: {path} is not UTF-8 text."
    
    end = min(offset + limit - 1, len(lines))
    excerpt = lines[offset - 1 : end]
    if not excerpt:
        return f"No lines found. {path} has {len(lines)} lines."
    return "\n".join(f"{i}: {line}" for i, line in enumerate(excerpt, start=offset))
