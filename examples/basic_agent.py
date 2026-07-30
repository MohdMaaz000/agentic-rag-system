"""
Basic Agentic RAG: a Pydantic AI agent with three tools (list_files, grep, read_file).
The agent picks tools to call iteratively until it has enough context to answer.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import nest_asyncio
from pydantic_ai import Agent

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from utils.tools import grep, list_files, read_file

load_dotenv()
nest_asyncio.apply()

# --------------------------------------------------------------
# Step 1: Define the agent
# --------------------------------------------------------------

model = os.getenv("AGENT_MODEL", "openai:gpt-4.1-nano")

agent = Agent(
    model,
    tools=[list_files, grep, read_file],
    instructions=(
        "Search notes with list_files, grep, read_file. Cite files. "
        "If evidence is missing, say so."
    ),
)


# --------------------------------------------------------------
# Step 2: Run a needle-in-haystack query
# --------------------------------------------------------------

if __name__ == "__main__":
    question = "Why does our nightly deploy job run at 03:47 UTC specifically?"

    result = agent.run_sync(question)

    print(f"\nQ: {question}\n")
    print("A:", result.output)
    print(f"\nUsage: {result.usage()}")
