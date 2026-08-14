import asyncio

from src.llm.orchestrator import run_with_fallback


async def fake_gemini(prompt: str):
    print("Fake Gemini called")

    raise Exception(
        "Gemini temporarily unavailable"
    )


async def fake_groq(prompt: str):
    print("Fake Groq called")

    return {
        "title": "Frontier AI",
        "description": (
            "Frontier AI is an artificial "
            "intelligence company."
        ),
        "sourceUrl": (
            "https://frontier-ai.example"
        ),
    }


async def fake_deepseek(prompt: str):
    print("Fake DeepSeek called")

    return {
        "title": "DeepSeek Fallback",
        "description": "Fallback provider.",
        "sourceUrl": (
            "https://example.com"
        ),
    }


async def main():

    providers = [
        (
            "Gemini",
            fake_gemini,
        ),
        (
            "Groq",
            fake_groq,
        ),
        (
            "DeepSeek",
            fake_deepseek,
        ),
    ]

    result = await run_with_fallback(
        "Extract information from this content.",
        providers,
    )

    print()
    print("========== FINAL RESULT ==========")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())