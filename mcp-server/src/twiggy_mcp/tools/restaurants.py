from mcp.server.mcpserver import Context

from twiggy_mcp.auth import get_access_token
from twiggy_mcp.client import BackendClient


async def search_restaurants(
    ctx: Context,
    city: str | None = None,
    cuisine: str | None = None
):
    client = BackendClient(get_access_token(ctx))

    params = {}

    if city:
        params["city"] = city

    if cuisine:
        params["cuisine"] = cuisine

    return await client.request(
        "GET",
        "/restaurants/search",
        params=params
    )


async def get_menu(
    restaurant_id: str,
    ctx: Context
):
    client = BackendClient(get_access_token(ctx))

    return await client.request(
        "GET",
        f"/restaurants/{restaurant_id}/menu"
    )
