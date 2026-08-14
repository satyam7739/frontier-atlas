import asyncio
from datetime import datetime, timezone

from src.ingestion.ingestion_pipeline import (
    IngestionPipeline,
)

from src.ingestion.item_extractor import (
    extract_items,
)

from src.ingestion.feed_fetcher import (
    discover_feed,
)

from src.ingestion.real_sources import (
    get_signal_sources,
)

from src.ingestion.freshness import (
    is_within_24_hours,
)


async def main():

    sources = get_signal_sources()

    now = datetime.now(
        timezone.utc
    )

    crawler = IngestionPipeline()

    print()
    print(
        "========== REAL SIGNAL SOURCES =========="
    )

    print(
        "TOTAL SOURCES:",
        len(sources),
    )

    successful_sources = 0
    failed_sources = 0
    total_items = 0
    fresh_items = 0

    for source in sources:

        print()
        print(
            "----------------------------------------"
        )

        print(
            "SOURCE:",
            source.name,
        )

        print(
            "TYPE:",
            source.source_type.value,
        )

        print(
            "URL:",
            source.url,
        )

        # --------------------------------
        # HTML crawl
        # --------------------------------

        try:

            results = await crawler.run(
                [source],
                now=now,
            )

        except Exception as error:

            failed_sources += 1

            print(
                "CRAWLER ERROR:",
                error,
            )

            continue

        if not results:

            failed_sources += 1

            print(
                "NO CRAWL RESULT"
            )

            continue

        result = results[0]

        if not result.success:

            failed_sources += 1

            print(
                "CRAWL FAILED:",
                result.error,
            )

            continue

        successful_sources += 1

        if result.page is None:

            print(
                "PAGE MISSING"
            )

            continue

        print(
            "PAGE CRAWLED: YES"
        )

        print(
            "PAGE LENGTH:",
            len(result.page.text),
        )

        # --------------------------------
        # HTML item extraction
        # --------------------------------

        try:

            items = extract_items(
                result.page.text,
                source.url,
            )

        except Exception as error:

            print(
                "HTML EXTRACTION ERROR:",
                error,
            )

            items = []

        print(
            "HTML ITEMS:",
            len(items),
        )

        # --------------------------------
        # RSS / Atom fallback
        # --------------------------------

        if not items:

            print(
                "Trying RSS / Atom endpoints..."
            )

            try:

                feed_result = (
                    await discover_feed(
                        source.url
                    )
                )

            except Exception as error:

                print(
                    "FEED DISCOVERY ERROR:",
                    error,
                )

                feed_result = None

            if feed_result is not None:

                items = (
                    feed_result.items
                )

                print(
                    "FEED URL:",
                    feed_result.feed_url,
                )

                print(
                    "FEED ITEMS:",
                    len(items),
                )

            else:

                print(
                    "NO RSS / ATOM FEED FOUND"
                )

        # --------------------------------
        # Count items
        # --------------------------------

        total_items += len(items)

        source_fresh = 0

        for item in items:

            if is_within_24_hours(
                item.published_at,
                now=now,
            ):

                source_fresh += 1

                print(
                    "FRESH:",
                    item.title,
                )

        fresh_items += source_fresh

        print(
            "FRESH ITEMS:",
            source_fresh,
        )

    # --------------------------------
    # Final summary
    # --------------------------------

    print()
    print(
        "========== SUMMARY =========="
    )

    print(
        "SOURCES:",
        len(sources),
    )

    print(
        "SUCCESSFUL SOURCES:",
        successful_sources,
    )

    print(
        "FAILED SOURCES:",
        failed_sources,
    )

    print(
        "TOTAL ITEMS:",
        total_items,
    )

    print(
        "FRESH ITEMS:",
        fresh_items,
    )

    print()
    print(
        "REAL SOURCE DISCOVERY COMPLETE"
    )


if __name__ == "__main__":
    asyncio.run(main())