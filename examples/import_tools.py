"""
Import the search tools and test execution.

Demonstrates importing list_files, grep, and read_file from utils/tools.py.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from utils.tools import grep, list_files, read_file

# --------------------------------------------------------------
# Tool 1: list_files. Discover what's in the notes folder.
# --------------------------------------------------------------

print("Files in notes/:")
for f in list_files():
    print(f"  {f}")


# --------------------------------------------------------------
# Tool 2: grep. Find lines matching a pattern across all files.
# --------------------------------------------------------------

print("\nGrep for 'connection pool':")
for hit in grep("connection pool"):
    print(f"  {hit}")


# --------------------------------------------------------------
# Tool 3: read_file. Pull the body of one file.
# --------------------------------------------------------------

print("\nFirst 200 chars of 04-architecture-decisions.md:")
print(read_file("04-architecture-decisions.md")[:200])
