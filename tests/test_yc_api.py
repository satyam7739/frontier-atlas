import asyncio

from src.startups.yc_api import (
    fetch_yc_companies,
)


async def main():

    print()
    print(
        "========== REAL YC API TEST =========="
    )

    companies = (
        await fetch_yc_companies()
    )

    print(
        "COMPANIES FOUND:",
        len(companies),
    )

    assert len(companies) >= 1000

    print()

    for company in companies[:5]:

        print(
            company
        )

    print()
    print(
        "REAL YC API TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())