import asyncio

from src.llm.pipeline import (
    extract_and_validate,
)

from src.storage.pipeline_store import (
    PipelineStore,
)


async def main():

    # Use a separate test database.
    store = PipelineStore(
        "data/test_pipeline_records.jsonl"
    )

    content = """
    Frontier AI is an artificial intelligence
    company.

    It builds AI tools for developers.

    Website:
    https://frontier-ai.example
    """

    # --------------------------------
    # 1. Run extraction pipeline
    # --------------------------------

    result = await extract_and_validate(
        content,
        "Example Source",
    )

    print()
    print("PIPELINE SUCCESS:")
    print(result["success"])

    print()
    print("PIPELINE ERRORS:")
    print(result["errors"])

    if not result["success"]:
        return

    # --------------------------------
    # 2. Store validated record
    # --------------------------------

    stored = store.save(
        result["record"]
    )

    print()
    print("RECORD STORED:")
    print(stored)

    # --------------------------------
    # 3. Try storing same record again
    # --------------------------------

    duplicate = store.save(
        result["record"]
    )

    print()
    print("DUPLICATE STORED:")
    print(duplicate)

    # --------------------------------
    # 4. Count records
    # --------------------------------

    print()
    print("TOTAL RECORDS:")
    print(store.count())


if __name__ == "__main__":
    asyncio.run(main())