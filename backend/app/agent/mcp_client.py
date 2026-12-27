
import httpx2 as httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


import os

MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8001/mcp"
)


async def get_mcp_tools(access_token: str):

    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {access_token}"}
    ) as http_client:

        async with streamable_http_client(
            MCP_SERVER_URL,
            http_client=http_client
        ) as (read_stream, write_stream):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                result = await session.list_tools()

                return result.tools
