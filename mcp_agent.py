import asyncio
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

client = genai.Client()

async def main():
    server_params = StdioServerParameters(
        command=r".\venv\Scripts\python.exe",
        args=["mcp_server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. Discover tools from the MCP server and convert to Gemini tool schemas
            mcp_tools = await session.list_tools()
            print("Connected to MCP Server! Discovered tools:", [t.name for t in mcp_tools.tools])

            gemini_tools = [
                types.Tool(
                    function_declarations=[
                        types.FunctionDeclaration(
                            name=t.name,
                            description=t.description,
                            parameters=t.input_schema,  # MCP v2 uses snake_case
                        )
                        for t in mcp_tools.tools
                    ]
                )
            ]

            # 2. Start the conversation history
            contents = [
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(
                            text="Audit 'pipeline_logs.csv' for data quality issues and save a clean summary to 'mcp_audit_report.md'."
                        )
                    ],
                )
            ]

            print("\nRunning Gemini Agent via MCP...")

            # 3. The explicit Agent Loop
            while True:
                response = await client.aio.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=contents,
                    config=types.GenerateContentConfig(
                        tools=gemini_tools,
                        temperature=0,
                    ),
                )

                candidate = response.candidates[0].content
                contents.append(candidate)

                # Check if Gemini asked to call any MCP tools
                tool_calls = [p.function_call for p in candidate.parts if p.function_call]

                if not tool_calls:
                    print("\nAgent Final Response:")
                    print(response.text)
                    break

                # Execute each requested tool on the MCP server
                tool_response_parts = []
                for call in tool_calls:
                    print(f"  -> Calling MCP tool: {call.name}({dict(call.args)})")
                    result = await session.call_tool(call.name, arguments=dict(call.args))
                    output_text = "\n".join(c.text for c in result.content if hasattr(c, "text"))

                    tool_response_parts.append(
                        types.Part.from_function_response(
                            name=call.name,
                            response={"result": output_text},
                        )
                    )

                contents.append(types.Content(role="user", parts=tool_response_parts))

if __name__ == "__main__":
    asyncio.run(main())