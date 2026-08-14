import asyncio

from src.llm.orchestrator import (
    run_with_fallback,
)


async def failing_gemini(prompt: str):
    raise Exception(
        "Gemini temporarily unavailable"
    )


async def failing_groq(prompt: str):
    raise Exception(
        "Groq temporarily unavailable"
    )


async def failing_deepseek(prompt: str):
    raise Exception(
        "DeepSeek temporarily unavailable"
    )


async def main():

    providers = [
        (
            "Gemini",
            failing_gemini,
        ),
        (
            "Groq",
            failing_groq,
        ),
        (
            "DeepSeek",
            failing_deepseek,
        ),
    ]

    result = await run_with_fallback(
        "Extract AI company information.",
        providers,
    )

    print()
    print("========== FINAL RESULT ==========")

    print("SUCCESS:")
    print(result["success"])

    print()
    print("PROVIDER:")
    print(result["provider"])

    print()
    print("DATA:")
    print(result["data"])

    print()
    print("ERRORS:")

    for error in result["errors"]:
        print(error)


if __name__ == "__main__":
    asyncio.run(main())