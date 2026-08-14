import asyncio

from src.ingestion.fetcher import (
    AsyncFetcher,
)


async def main():

    fetcher = AsyncFetcher(
        timeout=15.0,
        max_attempts=3,
    )

    html = await fetcher.fetch(
        "https://example.com"
    )

    print()
    print(
        "========== FETCH TEST =========="
    )

    print(
        "RESPONSE LENGTH:",
        len(html),
    )

    print(
        "CONTAINS EXAMPLE:",
        "Example Domain" in html,
    )

    assert len(html) > 0

    assert (
        "Example Domain" in html
    )

    print()
    print(
        "FETCH TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())