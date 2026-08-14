import asyncio

from src.ingestion.llm_ingestion import (
    LLMIngestionPipeline,
)

from src.ingestion.models import (
    SourceConfig,
    SourceType,
)


async def main():

    sources = [
        SourceConfig(
            name="Example Startup",
            url="https://example.com",
            source_type=SourceType.STARTUPS,
        )
    ]

    pipeline = LLMIngestionPipeline()

    results = await pipeline.run(
        sources
    )

    print()
    print(
        "========== LLM INGESTION =========="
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
            result.source_type,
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
            "ERRORS:",
            result.errors,
        )

        if result.record:

            print(
                "RECORD ID:",
                result.record.get(
                    "recordId"
                ),
            )

            print(
                "PROVIDER:",
                result.record.get(
                    "llm",
                    {},
                ).get(
                    "provider"
                ),
            )

            print(
                "TITLE:",
                result.record.get(
                    "content",
                    {},
                ).get(
                    "title"
                ),
            )

    assert len(results) == 1

    result = results[0]

    assert result.success is True

    assert result.record is not None

    assert result.record.get(
        "recordId"
    )

    assert result.record.get(
        "schemaVersion"
    ) == "1.0"

    assert result.record.get(
        "llm",
        {},
    ).get(
        "provider"
    )

    print()
    print(
        "LLM INGESTION TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())