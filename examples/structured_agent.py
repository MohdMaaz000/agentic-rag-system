"""
Structured output: enforcing a SearchAnswer Pydantic schema with citations.
Downstream code receives typed JSON output rather than unstructured text prose.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import nest_asyncio
from pydantic import BaseModel, Field
from pydantic_ai import Agent

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from utils.tools import grep, list_files, read_file

load_dotenv()
nest_asyncio.apply()

# --------------------------------------------------------------
# Step 1: Define answer schema
# --------------------------------------------------------------

class Citation(BaseModel):
    """One source backing a claim in the answer."""

    file: str = Field(
        description="Relative path to the markdown file, e.g. '03-incident-2024-q3.md'"
    )
    quote: str = Field(
        description="The exact line(s) from the file that support the claim"
    )
    line_number: int = Field(description="The line number of the quote")


class SearchAnswer(BaseModel):
    """Structured answer with at least one citation per claim."""

    answer: str = Field(description="The answer in plain English")
    citations: list[Citation] = Field(
        description="Files and quotes that support the answer"
    )


# --------------------------------------------------------------
# Step 2: Wire output_type into agent
# --------------------------------------------------------------

model = os.getenv("AGENT_MODEL", "openai:gpt-4.1-nano")

agent = Agent(
    model,
    tools=[list_files, grep, read_file],
    output_type=SearchAnswer,
    instructions=(
        "Search notes with list_files, grep, read_file. Cite files. "
        "If evidence is missing, say so."
    ),
)


# --------------------------------------------------------------
# Step 3: Run execution and display structured response
# --------------------------------------------------------------

if __name__ == "__main__":
    result = agent.run_sync(
        "Why does our nightly deploy job run at 03:47 UTC specifically?"
    )
    answer = result.output

    print(f"Answer: {answer.answer}")
    print("Citations:")
    for c in answer.citations:
        print(f"  - {c.file}:{c.line_number}")
        print(f"      {c.quote}")
