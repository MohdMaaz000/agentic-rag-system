"""
Production agent using pure Python search tools (no OS ripgrep dependency).

Designed for cloud serverless/PaaS deployments (Hugging Face Spaces, AWS Lambda, Render).
"""

import os
import time
import logging
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_ai import Agent, UsageLimits

load_dotenv()

from tools_pure_python import list_files, grep, read_file

logger = logging.getLogger(__name__)


class Citation(BaseModel):
    file: str = Field(description="Relative path to markdown file")
    quote: str = Field(description="Exact quote from file")


class SearchAnswer(BaseModel):
    answer: str = Field(description="Answer in plain English")
    citations: list[Citation] = Field(description="Files and quotes")


model = os.getenv("AGENT_MODEL", "openai:gpt-4.1-nano")

agent = Agent(
    model,
    tools=[list_files, grep, read_file],
    output_type=SearchAnswer,
    instructions=(
        "Answer from notes with citations. Use grep context or read_file ranges. "
        "Adapt to Error/No matches. Always cite specific files and quotes."
    ),
)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    start = time.perf_counter()
    result = agent.run_sync(
        "Why does our nightly deploy job run at 03:47 UTC specifically?",
        usage_limits=UsageLimits(request_limit=20),
    )
    elapsed = time.perf_counter() - start

    print("\nAgent:", result.output.answer)
    print("\nCitations:")
    for citation in result.output.citations:
        print(f"  - {citation.file}")
        for line in citation.quote.splitlines():
            print(f"      {line}")

    usage = result.usage()
    print(
        f"\nUsage: {usage.requests} requests, {usage.tool_calls} tool_calls, "
        f"{usage.input_tokens} input + {usage.output_tokens} output tokens, {elapsed:.1f}s"
    )
