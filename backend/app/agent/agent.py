import json

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from app.agent.llm import client, MODEL
from app.agent.mcp_client import MCP_SERVER_URL


async def run_agent(message: str, access_token: str):

    async with streamablehttp_client(
        MCP_SERVER_URL,
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    ) as (read_stream, write_stream, get_session_id):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            mcp_tools = await session.list_tools()

            tools = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema,
                    },
                }
                for tool in mcp_tools.tools
            ]

            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are Twiggy AI, a food ordering assistant. "
                        "Use available tools to answer restaurant and "
                        "food-ordering requests. Never place an order "
                        "without explicit user confirmation."
                    ),
                },
                {
                    "role": "user",
                    "content": message,
                },
            ]

            for _ in range(5):

                response = client.chat.completions.create(
                    model=MODEL,
                    messages=messages,
                    tools=tools,
                    tool_choice="auto",
                )

                assistant_message = response.choices[0].message

                messages.append(assistant_message)

                if not assistant_message.tool_calls:
                    return assistant_message.content or ""

                for tool_call in assistant_message.tool_calls:

                    tool_name = tool_call.function.name
                    arguments = json.loads(
                        tool_call.function.arguments
                    )

                    result = await session.call_tool(
                        tool_name,
                        arguments
                    )

                    tool_result = [
                        item.text
                        for item in result.content
                        if hasattr(item, "text")
                    ]

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": "\n".join(tool_result),
                    })

            return "I couldn't complete that request. Please try again."
