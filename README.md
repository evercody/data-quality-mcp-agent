# Data Quality & DevOps Triage Agent (Gemini + MCP + Evals)

A hands-on exploration of end-to-end AI agent patterns using Python, the **Google Gen AI SDK (`google-genai`)**, **Model Context Protocol (`mcp` v2)**, and automated **LLM Evals**.

## What's Inside

* **`agent.py` — Autonomous Data Quality Auditor:** Uses tool calling (`list_files`, `read_csv_file`, `save_report`) to audit `pipeline_logs.csv` for duplicate runs, date format mismatches, missing values, and impossible negative metrics, outputting `audit_report.md`.
* **`pr_bot.py` — Human-in-the-Loop DevOps Triage Bot:** Simulates reading a failing script (`repo_dev/ingest.py`), pushing a proposed fix to an isolated branch (`branches/fix-run-105/`), and generating a Pull Request diff (`pull_requests/PR_fix-run-105.md`) targeting `dev` for human sign-off.
* **`mcp_server.py` & `mcp_agent.py` — Model Context Protocol (MCP) v2:** Decouples local file/CSV tools into a standalone `MCPServer` over `stdio`, allowing an async Gemini agent loop to dynamically discover and execute tools.
* **`evals.py` — Automated Evaluation Suite:** Benchmarks the auditing agent against deterministic test cases—including duplicate detection, negative/null metrics, mixed dates, and a clean-data false-positive trap.

## Quickstart

1. Create and activate a virtual environment:
   `python -m venv venv`
   `.\venv\Scripts\Activate`
2. Install dependencies:
   `pip install -r requirements.txt`
3. Set your Gemini API key:
   `$env:GEMINI_API_KEY="your_api_key_here"`
4. Run the MCP Agent or Evals:
   `python mcp_agent.py`
   `python evals.py`

---
*Built while mastering Python agents, MCP v2, and automated LLM evals.*
