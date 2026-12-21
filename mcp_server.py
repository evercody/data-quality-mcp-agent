import os
from mcp.server.mcpserver import MCPServer

# 1. Initialize a named MCP Server
mcp = MCPServer("LocalDataAuditor")

# 2. Register your exact functions as standardized MCP tools
@mcp.tool()
def list_files() -> list[str]:
    """List all files in the current working directory."""
    return [f for f in os.listdir(".") if os.path.isfile(f)]

@mcp.tool()
def read_csv_file(filename: str) -> str:
    """Read the raw text contents of a CSV file from the current directory."""
    if not os.path.exists(filename):
        return f"Error: File '{filename}' does not exist."
    with open(filename, "r", encoding="utf-8") as f:
        return f.read()

@mcp.tool()
def save_report(filename: str, content: str) -> str:
    """Save a text or markdown report to a file in the current directory."""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Successfully saved report to {filename}."

if __name__ == "__main__":
    mcp.run(transport="stdio")
