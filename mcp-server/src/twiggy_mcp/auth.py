import os
import time

import jwt
from dotenv import load_dotenv
from mcp.server.mcpserver import Context

load_dotenv()


def get_access_token(ctx: Context) -> str:
    headers = ctx.headers or {}
    authorization = headers.get("authorization", "")

    if not authorization.startswith("Bearer "):
        raise ValueError("Missing bearer token")

    token = authorization.split(" ", 1)[1].strip()

    if not token:
        raise ValueError("Empty bearer token")

    secret = os.getenv("JWT_SECRET_KEY")

    if not secret:
        raise RuntimeError("JWT_SECRET_KEY is not configured")

    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=["HS256"]
        )

        if not payload.get("sub"):
            raise ValueError("Invalid token: missing user ID")

        return token

    except jwt.InvalidTokenError:
        raise ValueError("Invalid or expired authentication token")
