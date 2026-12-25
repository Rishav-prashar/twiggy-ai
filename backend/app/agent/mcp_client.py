from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


MCP_SERVER_URL = "http://127.0.0.1:8001/mcp"


async def get_mcp_tools(access_token: str):
    async with streamable_http_client(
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

            result = await session.list_tools()

            return result.tools
