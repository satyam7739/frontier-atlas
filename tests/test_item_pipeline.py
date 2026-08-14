import asyncio
from datetime import datetime, timezone

from src.ingestion.item_pipeline import (
    process_items,
)

from src.storage.pipeline_store import (
    PipelineStore,
)


HTML = """
<html>
<body>

<article>

    <a href="/ai-news">
        New AI Startup Launches Product
    </a>

    <time datetime="2026-08-11T10:00:00+00:00">
        Today
    </time>

    <p>
        A new AI startup launched a product.
    </p>

</article>

<article>

    <a href="/old-news">
        Old AI News
    </a>

    <time datetime="2026-08-09T10:00:00+00:00">
        Old
    </time>

    <p>
        This article is too old.
    </p>

</article>

</body>
</html>
"""


async def main():

    store = PipelineStore(
        "data/test_item_pipeline.jsonl"
    )

    now = datetime(
        2026,
        8,
        11,
        12,
        0,
        0,
        tzinfo=timezone.utc,
    )

    results = await process_items(
        HTML,
        "Example News",
        "https://example.com",
        store,
        now=now,
    )

    print()
    print(
        "========== ITEM PIPELINE =========="
    )

    print(
        "TOTAL:",
        len(results),
    )

    for result in results:

        print()
        print(
            "TITLE:",
            result.title,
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
            "STORED:",
            result.stored,
        )

        print(
            "DUPLICATE:",
            result.duplicate,
        )

        print(
            "ERRORS:",
            result.errors,
        )

    assert len(results) == 2

    # First article is fresh.
    assert results[0].fresh is True

    # Second article is old.
    assert results[1].fresh is False

    print()
    print(
        "ITEM PIPELINE TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())