import asyncio

from src.llm.orchestrator import (
    run_with_fallback,
)

from src.llm.gemini_provider import (
    generate_structured_with_gemini,
)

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

    providers = [
        (
            "Gemini",
            generate_structured_with_gemini,
        ),
        (
            "Groq",
            generate_structured_with_groq,
        ),
        (
            "DeepSeek",
            generate_structured_with_deepseek,
        ),
    ]

    result = await run_with_fallback(
        CONTENT,
        providers,
    )

    print()
    print("========== FINAL RESULT ==========")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())