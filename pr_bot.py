import os
import difflib
from google import genai
from google.genai import types

client = genai.Client()

# Tool 1: Mirrors GET /_apis/git/repositories/{repo}/items (reads from 'dev')
def get_repo_file(filepath: str) -> str:
    """Read a file from the 'repo_dev' branch folder."""
    full_path = os.path.join("repo_dev", filepath)
    if not os.path.exists(full_path):
        return f"Error: {filepath} not found in repo_dev."
    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()

# Tool 2 & 3: Mirrors creating a branch and pushing updated code
def push_fix_to_branch(branch_name: str, filepath: str, fixed_code: str) -> str:
    """Create a new feature branch folder and write the fixed code to it."""
    branch_dir = os.path.join("branches", branch_name)
    os.makedirs(branch_dir, exist_ok=True)
    target_file = os.path.join(branch_dir, filepath)
    with open(target_file, "w", encoding="utf-8") as f:
        f.write(fixed_code)
    return f"Pushed updated '{filepath}' to branch '{branch_name}'."

# Tool 4: Mirrors POST /_apis/git/repositories/{repo}/pullrequests
def create_pull_request(source_branch: str, filepath: str, title: str, root_cause: str) -> str:
    """Open a simulated Pull Request targeting 'dev' with a unified code diff."""
    dev_file = os.path.join("repo_dev", filepath)
    branch_file = os.path.join("branches", source_branch, filepath)
    
    with open(dev_file, "r", encoding="utf-8") as f:
        old_lines = f.readlines()
    with open(branch_file, "r", encoding="utf-8") as f:
        new_lines = f.readlines()
        
    diff = "".join(difflib.unified_diff(old_lines, new_lines, fromfile=f"dev/{filepath}", tofile=f"{source_branch}/{filepath}"))
    
    os.makedirs("pull_requests", exist_ok=True)
    pr_path = os.path.join("pull_requests", f"PR_{source_branch}.md")
    with open(pr_path, "w", encoding="utf-8") as f:
        f.write(f"# Pull Request: {title}\n")
        f.write(f"**Source:** `{source_branch}` -> **Target:** `dev` (Hardcoded)\n\n")
        f.write(f"## Root Cause & Fix Summary\n{root_cause}\n\n")
        f.write(f"## Code Diff\n```diff\n{diff}\n```\n")
        
    return f"Pull Request created at {pr_path} awaiting human approval."

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        system_instruction=(
            "You are an automated DevOps triage agent. When given a staging error trace: "
            "1) Inspect the failing file in repo_dev. "
            "2) Push a clean fix to a new branch named 'fix-run-105'. "
            "3) Open a Pull Request targeting 'dev' explaining the root cause."
        ),
        tools=[get_repo_file, push_fix_to_branch, create_pull_request],
        temperature=0
    )
)

staging_alert = """
STAGING PIPELINE FAILED (Run #105)
File: ingest.py
Traceback:
  File "ingest.py", line 9, in load_sales
    total += int(row["rows_processed"])
ValueError: invalid literal for int() with base 10: ''
"""

print("Staging alert received. Agent triaging...")
response = chat.send_message(staging_alert)
print("\nAgent:", response.text)