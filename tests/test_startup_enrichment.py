import asyncio

from src.startups.startup_enrichment import (
    fetch_company_page,
    extract_description,
)


async def main():

    print()
    print(
        "========== STARTUP ENRICHMENT TEST =========="
    )

    url = "https://example.com"

    html = await fetch_company_page(
        url
    )

    assert html is not None

    print(
        "PAGE FETCH: PASS"
    )

    description = extract_description(
        html
    )

    print(
        "DESCRIPTION:",
        description,
    )

    print()
    print(
        "STARTUP ENRICHMENT TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())