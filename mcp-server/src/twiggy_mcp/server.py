
import asyncio
import os

from mcp.server.mcpserver import MCPServer

from twiggy_mcp.tools.restaurants import search_restaurants, get_menu
from twiggy_mcp.tools.cart import view_cart, add_to_cart, remove_from_cart
from twiggy_mcp.tools.orders import (
    preview_order,
    place_order,
    track_order,
    cancel_order,
)

server = MCPServer(
    name="twiggy-ai",
    instructions="MCP server for Twiggy AI food ordering."
)

server.tool()(search_restaurants)
server.tool()(get_menu)

server.tool()(view_cart)
server.tool()(add_to_cart)
server.tool()(remove_from_cart)

server.tool()(preview_order)
server.tool()(place_order)
server.tool()(track_order)
server.tool()(cancel_order)


def main():
    port = int(os.environ.get("PORT", "8001"))

    asyncio.run(
        server.run_streamable_http_async(
            host="0.0.0.0",
            port=port,
            streamable_http_path="/mcp"
        )
    )


if __name__ == "__main__":
    main()
