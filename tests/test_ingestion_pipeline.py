import asyncio
from datetime import datetime, timezone

from src.ingestion.ingestion_pipeline import (
    IngestionPipeline,
)

from src.ingestion.models import (
    SourceConfig,
    SourceType,
)


async def main():

    sources = [
        SourceConfig(
            name="Example News",
            url="https://example.com",
            source_type=SourceType.NEWS,
        ),
        SourceConfig(
            name="Example Startup",
            url="https://example.com",
            source_type=SourceType.STARTUPS,
        ),
    ]

    pipeline = IngestionPipeline()

    now = datetime(
        2026,
        8,
        11,
        12,
        0,
        0,
        tzinfo=timezone.utc,
    )

    results = await pipeline.run(
        sources,
        now=now,
    )

    print()
    print(
        "========== INGESTION PIPELINE =========="
    )

    print(
        "TOTAL:",
        len(results),
    )

    for result in results:

        print()
        print(
            "SOURCE:",
            result.source_name,
        )

        print(
            "TYPE:",
            result.source_type.value,
        )

        print(
            "SUCCESS:",
            result.success,
        )

        print(
            "FRESH:",
            result.fresh,
        )

        print(
            "ERROR:",
            result.error,
        )

        if result.page:

            print(
                "TITLE:",
                result.page.title,
            )

            print(
                "TEXT LENGTH:",
                len(result.page.text),
            )

    assert len(results) == 2

    assert all(
        result.success
        for result in results
    )

    print()
    print(
        "INGESTION PIPELINE TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())