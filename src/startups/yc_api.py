from src.startups.startup_api import (
    fetch_json,
)

YC_API_URL = (
    "https://yc-oss.github.io/"
    "api/companies/all.json"
)


async def fetch_yc_companies() -> list[dict]:

    data = await fetch_json(
        YC_API_URL
    )

    if not isinstance(
        data,
        list,
    ):
        raise ValueError(
            "YC API did not return a list"
        )

    return data