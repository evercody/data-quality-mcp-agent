import os
from google import genai
from google.genai import types

client = genai.Client()

# Tool 1: Let the agent see what files exist in your folder
def list_files() -> list[str]:
    """List all files in the current working directory."""
    return [f for f in os.listdir(".") if os.path.isfile(f)]

# Tool 2: Let the agent read a CSV file
def read_csv_file(filename: str) -> str:
    """Read the raw text contents of a CSV file from the current directory.
    
    Args:
        filename: The exact name of the CSV file to read.
    """
    if not os.path.exists(filename):
        return f"Error: File '{filename}' does not exist."
    with open(filename, "r", encoding="utf-8") as f:
        return f.read()

# Tool 3: Let the agent write a report back to your disk
def save_report(filename: str, content: str) -> str:
    """Save a text or markdown report to a file in the current directory.
    
    Args:
        filename: The output filename (e.g., 'audit_report.md').
        content: The full text content to write into the file.
    """
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Successfully saved report to {filename}."

# Wire all 3 tools into the agent
chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        tools=[list_files, read_csv_file, save_report],
        temperature=0
    )
)

prompt = (
    "Find any CSV files in my folder, audit the data for quality issues "
    "(like duplicates, formatting bugs, missing values, or impossible numbers), "
    "and save a clean summary of your findings to 'audit_report.md'."
)

print("Agent is working...")
response = chat.send_message(prompt)

print("\nAgent Final Message:")
print(response.text)