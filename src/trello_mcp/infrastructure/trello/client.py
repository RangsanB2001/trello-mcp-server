from typing import Any

import httpx


class TrelloApiError(Exception):
    """Raised when Trello returns a failed API response."""


class TrelloClient:
    def __init__(
        self,
        base_url: str,
        api_key: str,
        token: str,
        timeout: float = 30.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.token = token
        self.timeout = timeout

    async def request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> Any:
        query_params = {
            "key": self.api_key,
            "token": self.token,
        }
        if params:
            query_params.update(
                {key: value for key, value in params.items() if value is not None}
            )

        url = f"{self.base_url}{path}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.request(method=method, url=url, params=query_params)

        if response.status_code >= 400:
            raise TrelloApiError(
                f"Trello API error {response.status_code}: {response.text}"
            )
        if not response.content:
            return None
        return response.json()

    async def get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> Any:
        return await self.request("GET", path, params)

    async def post(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> Any:
        return await self.request("POST", path, params)

    async def put(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> Any:
        return await self.request("PUT", path, params)
