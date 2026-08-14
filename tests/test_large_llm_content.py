import asyncio

from src.llm.pipeline import (
    extract_and_validate,
)


async def main():

    content = """
    Frontier AI is an artificial
    intelligence company.

    It builds AI tools for developers.

    Website:
    https://example.com
    """

    # Make the content intentionally large.
    content = content * 1000

    result = await extract_and_validate(
        content,
        "Example Startup",
        source_url="https://example.com",
    )

    print()
    print(
        "========== LARGE CONTENT =========="
    )

    print(
        "SUCCESS:",
        result["success"],
    )

    print(
        "PROVIDER:",
        result.get("provider"),
    )

    print(
        "ERRORS:",
        result["errors"],
    )

    if result["record"]:

        print(
            "RECORD ID:",
            result["record"].get(
                "recordId"
            ),
        )

    assert result["success"] is True

    assert result["record"] is not None

    print()
    print(
        "LARGE CONTENT TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())