import asyncio

from src.startups.yc_fetcher import (
    fetch_yc_page,
    parse_yc_page,
)


async def main():

    print()
    print(
        "========== YC REAL SOURCE TEST =========="
    )

    page = await fetch_yc_page(
        page=1
    )

    print(
        "PAGE LENGTH:",
        len(page),
    )

    startups = parse_yc_page(
        page,
        "https://www.ycombinator.com/companies",
    )

    print(
        "STARTUPS FOUND:",
        len(startups),
    )

    for startup in startups[:10]:

        print(
            startup.name,
            "->",
            startup.url,
        )

    assert len(startups) > 0

    print()
    print(
        "YC REAL SOURCE TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())