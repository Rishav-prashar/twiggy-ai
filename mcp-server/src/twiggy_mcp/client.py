
import os
import httpx


class BackendClient:
    def __init__(self, access_token: str):
        self.base_url = os.getenv(
            "BACKEND_URL",
            "http://127.0.0.1:8000"
        ).rstrip("/")

        self.access_token = access_token

    async def request(self, method: str, path: str, **kwargs):
        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        async with httpx.AsyncClient(
            base_url=self.base_url,
            headers=headers,
            timeout=30.0
        ) as client:
            response = await client.request(
                method,
                path,
                **kwargs
            )

            response.raise_for_status()
            return response.json()
