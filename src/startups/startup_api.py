import httpx


async def fetch_json(
    url: str,
    *,
    params: dict | None = None,
) -> dict | list:

    headers = {
        "User-Agent": (
            "FrontierAtlas/1.0"
        ),
        "Accept": "application/json",
    }

    async with httpx.AsyncClient(
        timeout=60.0,
        follow_redirects=True,
        headers=headers,
    ) as client:

        response = await client.get(
            url,
            params=params,
        )

        response.raise_for_status()

        return response.json()