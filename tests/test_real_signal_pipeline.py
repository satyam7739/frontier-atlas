import asyncio
from datetime import datetime, timezone

from src.ingestion.models import (
    SourceConfig,
    SourceType,
)

from src.ingestion.real_signal_pipeline import (
    process_signal_page,
)

from src.storage.pipeline_store import (
    PipelineStore,
)


HTML = """
<html>
<body>

<article>

    <a href="/ai-story">
        AI Startup Releases New Model
    </a>

    <time datetime="2026-08-11T10:00:00+00:00">
        Today
    </time>

    <p>
        A new artificial intelligence startup
        released a new model for developers.
    </p>

</article>

<article>

    <a href="/old-story">
        Old AI Story
    </a>

    <time datetime="2026-08-09T10:00:00+00:00">
        Old
    </time>

    <p>
        This story is outside the freshness window.
    </p>

</article>

</body>
</html>
"""


async def main():

    store = PipelineStore(
        "data/test_real_signal.jsonl"
    )

    source = SourceConfig(
        name="Example AI News",
        url="https://example.com",
        source_type=SourceType.NEWS,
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

    result = await process_signal_page(
        HTML,
        source,
        store,
        now=now,
    )

    print()
    print(
        "========== REAL SIGNAL PIPELINE =========="
    )

    print(
        "SOURCE:",
        result.source_name,
    )

    print(
        "TOTAL ITEMS:",
        result.total_items,
    )

    print(
        "FRESH ITEMS:",
        result.fresh_items,
    )

    print(
        "STORED:",
        result.stored,
    )

    print(
        "DUPLICATES:",
        result.duplicates,
    )

    print(
        "FAILED:",
        result.failed,
    )

    print(
        "ERRORS:",
        result.errors,
    )

    assert result.total_items == 2

    assert result.fresh_items == 1

    assert result.stored == 1

    print()
    print(
        "REAL SIGNAL PIPELINE TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())