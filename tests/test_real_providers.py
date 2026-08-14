import asyncio

from src.llm.groq_provider import (
    generate_structured_with_groq,
)

from src.llm.deepseek_provider import (
    generate_structured_with_deepseek,
)


CONTENT = """
Frontier AI is an artificial intelligence company.

It builds AI tools for developers.

Official website:
https://frontier-ai.example
"""


async def main():

    print("========== GROQ ==========")

    try:
        result = await generate_structured_with_groq(
            CONTENT
        )

        print(result)

    except Exception as error:
        print("Groq failed:")
        print(error)

    print()

    print("========== DEEPSEEK ==========")

    try:
        result = await generate_structured_with_deepseek(
            CONTENT
        )

        print(result)

    except Exception as error:
        print("DeepSeek failed:")
        print(error)


if __name__ == "__main__":
    asyncio.run(main())