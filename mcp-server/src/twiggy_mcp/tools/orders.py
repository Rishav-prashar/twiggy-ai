from uuid import UUID

from mcp.server.mcpserver import Context

from twiggy_mcp.auth import get_access_token
from twiggy_mcp.client import BackendClient


async def preview_order(ctx: Context):
    client = BackendClient(get_access_token(ctx))

    return await client.request(
        "POST",
        "/orders/preview"
    )


async def place_order(
    ctx: Context,
    confirmation_id: str,
    user_confirmed: bool,
    high_value_confirmed: bool = False
):
    client = BackendClient(get_access_token(ctx))

    return await client.request(
        "POST",
        "/orders/place",
        json={
            "confirmation_id": str(UUID(confirmation_id)),
            "user_confirmed": user_confirmed,
            "high_value_confirmed": high_value_confirmed
        }
    )


async def track_order(
    ctx: Context,
    order_id: str
):
    client = BackendClient(get_access_token(ctx))

    return await client.request(
        "GET",
        f"/orders/{order_id}"
    )


async def cancel_order(
    ctx: Context,
    order_id: str
):
    client = BackendClient(get_access_token(ctx))

    return await client.request(
        "POST",
        f"/orders/{order_id}/cancel"
    )
