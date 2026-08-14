import asyncio

from src.llm.gemini_provider import (
    generate_with_gemini,
)


async def main():

    prompt = """
    Return exactly one sentence.

    Explain what artificial intelligence is.
    """

    result = await generate_with_gemini(
        prompt
    )

    print("Gemini response:")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())