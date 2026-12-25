from mcp.server.mcpserver import Context

from twiggy_mcp.auth import get_access_token
from twiggy_mcp.client import BackendClient


async def view_cart(ctx: Context):
    client = BackendClient(get_access_token(ctx))

    return await client.request(
        "GET",
        "/cart/"
    )


async def add_to_cart(
    ctx: Context,
    dish_id: str,
    quantity: int = 1
):
    client = BackendClient(get_access_token(ctx))

    return await client.request(
        "POST",
        "/cart/items",
        json={
            "dish_id": dish_id,
            "quantity": quantity
        }
    )


async def remove_from_cart(
    ctx: Context,
    dish_id: str
):
    client = BackendClient(get_access_token(ctx))

    return await client.request(
        "DELETE",
        f"/cart/items/{dish_id}"
    )
