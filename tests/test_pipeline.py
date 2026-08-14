import asyncio

from src.llm.pipeline import (
    extract_and_validate,
)


async def main():

    content = """
    Frontier AI is an artificial intelligence company.

    It builds AI tools for developers.

    Official website:
    https://frontier-ai.example
    """

    result = await extract_and_validate(
        content=content,
        source_name="Example Source",
    )

    print("SUCCESS:")
    print(result["success"])

    print()

    print("ERRORS:")
    print(result["errors"])

    print()

    print("RECORD:")
    print(result["record"])


if __name__ == "__main__":
    asyncio.run(main())