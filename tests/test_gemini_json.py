import asyncio

from src.llm.gemini_provider import (
    generate_structured_with_gemini,
)


async def main():

    content = """
    Frontier AI is an artificial intelligence company.

    It builds AI tools for developers.

    Website:
    https://frontier-ai.example
    """

    result = await generate_structured_with_gemini(
        content
    )

    print("Gemini JSON:")
    print(result)

    print()
    print("Python type:")
    print(type(result))


if __name__ == "__main__":
    asyncio.run(main())