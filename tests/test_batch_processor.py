import asyncio

from src.storage.batch_processor import (
    process_batch,
)

from src.storage.pipeline_store import (
    PipelineStore,
)


async def main():

    store = PipelineStore(
        "data/test_batch.jsonl"
    )

    sources = [
        {
            "source_name": "Source One",
            "content": """
            Frontier AI is an artificial
            intelligence company.

            Website:
            https://frontier-ai.example
            """,
        },
        {
            "source_name": "Source Two",
            "content": """
            Example AI builds software
            for developers.

            Website:
            https://example.com
            """,
        },
        {
            "source_name": "Broken Source",
            "content": "",
        },
    ]

    result = await process_batch(
        sources,
        store,
    )

    print()
    print(
        "========== BATCH RESULT =========="
    )

    print(
        "TOTAL:",
        result["total"],
    )

    print(
        "SUCCESSFUL:",
        result["successful"],
    )

    print(
        "STORED:",
        result["stored"],
    )

    print(
        "DUPLICATES:",
        result["duplicates"],
    )

    print(
        "FAILED:",
        result["failed"],
    )

    print(
        "ERRORS:",
        result["errors"],
    )

    print(
        "STORED RECORDS:",
        store.count(),
    )


if __name__ == "__main__":
    asyncio.run(main())