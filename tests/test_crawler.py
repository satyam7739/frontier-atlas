import asyncio

from src.ingestion.crawler import (
    AsyncCrawler,
)

from src.ingestion.models import (
    SourceConfig,
    SourceType,
)


async def main():

    sources = [
        SourceConfig(
            name="Example One",
            url="https://example.com",
            source_type=SourceType.NEWS,
        ),

        SourceConfig(
            name="Example Two",
            url="https://example.com",
            source_type=SourceType.PRODUCTS,
        ),

        SourceConfig(
            name="Disabled Source",
            url="https://example.com",
            source_type=SourceType.STARTUPS,
            enabled=False,
        ),
    ]

    crawler = AsyncCrawler(
        max_concurrency=2
    )

    results = await crawler.crawl(
        sources
    )

    print()
    print(
        "========== CRAWLER TEST =========="
    )

    print(
        "TOTAL RESULTS:",
        len(results),
    )

    for result in results:

        print()
        print(
            "SOURCE:",
            result.source.name,
        )

        print(
            "SUCCESS:",
            result.success,
        )

        print(
            "CONTENT LENGTH:",
            (
                len(result.content)
                if result.content
                else 0
            ),
        )

        print(
            "ERROR:",
            result.error,
        )

    assert len(results) == 2

    assert all(
        result.success
        for result in results
    )

    assert all(
        result.content
        for result in results
    )

    print()
    print(
        "CRAWLER TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())