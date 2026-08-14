import asyncio

from src.llm.orchestrator import (
    run_with_fallback,
)


async def failing_provider(
    prompt: str,
):
    print(
        "Fake provider received prompt"
    )

    raise Exception(
        "Provider temporarily unavailable"
    )


async def successful_provider(
    prompt: str,
):
    print(
        "Successful provider received prompt"
    )

    return {
        "entityName": "Example AI",
        "description": "AI company",
        "sourceUrl": "https://example.com",
    }


async def main():

    providers = [
        (
            "Fake Gemini",
            failing_provider,
        ),
        (
            "Fake Groq",
            failing_provider,
        ),
        (
            "Fake DeepSeek",
            successful_provider,
        ),
    ]

    result = await run_with_fallback(
        prompt="Extract AI company information.",
        providers=providers,
    )

    print()
    print("FINAL RESULT")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())