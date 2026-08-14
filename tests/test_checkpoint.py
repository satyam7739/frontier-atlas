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
        "data/test_checkpoint.jsonl"
    )

    pipeline = BatchIngestion(
        store
    )

    sources = [
        SourceConfig(
            name="Example Startup",
            url="https://example.com",
            source_type=SourceType.STARTUPS,
        )
    ]

    # --------------------------------
    # First run
    # --------------------------------

    first = await pipeline.run(
        sources
    )

    print()
    print(
        "========== FIRST RUN =========="
    )

    print(first)

    assert first["total"] == 1
    assert first["skipped"] == 0

    # --------------------------------
    # Second run
    # --------------------------------

    second = await pipeline.run(
        sources
    )

    print()
    print(
        "========== SECOND RUN =========="
    )

    print(second)

    assert second["total"] == 1
    assert second["skipped"] == 1

    print()
    print(
        "CHECKPOINT TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())