import asyncio

from src.ingestion.batch_ingestion import (
    BatchIngestion,
)

from src.ingestion.models import (
    SourceConfig,
    SourceType,
)

from src.storage.pipeline_store import (
    PipelineStore,
)


async def main():

    store = PipelineStore(
        "data/test_batch_ingestion.jsonl"
    )

    sources = [
        SourceConfig(
            name="Example Startup",
            url="https://example.com",
            source_type=SourceType.STARTUPS,
        )
    ]

    pipeline = BatchIngestion(
        store
    )

    print()
    print(
        "========== BATCH INGESTION =========="
    )

    # --------------------------------
    # First run
    # --------------------------------

    first = await pipeline.run(
        sources
    )

    print()
    print(
        "FIRST RUN:"
    )

    print(first)

    assert first["total"] == 1

    # --------------------------------
    # Second run
    # --------------------------------

    second = await pipeline.run(
        sources
    )

    print()
    print(
        "SECOND RUN:"
    )

    print(second)

    assert second["total"] == 1

    print()
    print(
        "TOTAL STORED:",
        store.count(),
    )

    print()
    print(
        "BATCH INGESTION TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())