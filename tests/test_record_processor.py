import asyncio

from src.storage.pipeline_store import (
    PipelineStore,
)

from src.storage.record_processor import (
    process_record,
)


async def main():

    store = PipelineStore(
        "data/test_record_processor.jsonl"
    )

    content = """
    Frontier AI is an artificial
    intelligence company.

    It builds AI tools for developers.

    Website:
    https://example.com
    """

    # --------------------------------
    # First processing
    # --------------------------------

    first = await process_record(
        content,
        "Example Startup",
        store,
        source_url="https://example.com",
    )

    print()
    print(
        "========== FIRST RESULT =========="
    )

    print(
        "SUCCESS:",
        first["success"],
    )

    print(
        "STORED:",
        first["stored"],
    )

    print(
        "DUPLICATE:",
        first["duplicate"],
    )

    print(
        "ERRORS:",
        first["errors"],
    )

    # --------------------------------
    # Second processing
    # --------------------------------

    second = await process_record(
        content,
        "Example Startup",
        store,
        source_url="https://example.com",
    )

    print()
    print(
        "========== SECOND RESULT =========="
    )

    print(
        "SUCCESS:",
        second["success"],
    )

    print(
        "STORED:",
        second["stored"],
    )

    print(
        "DUPLICATE:",
        second["duplicate"],
    )

    print(
        "ERRORS:",
        second["errors"],
    )

    # --------------------------------
    # Assertions
    # --------------------------------

    assert first["success"] is True

    assert first["stored"] is True

    assert first["duplicate"] is False

    assert second["success"] is True

    assert second["stored"] is False

    assert second["duplicate"] is True

    assert store.count() == 1

    print()
    print(
        "RECORD PROCESSOR TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())