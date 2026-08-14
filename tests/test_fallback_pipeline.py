import asyncio

from datetime import datetime, timezone

from src.llm.orchestrator import (
    run_with_fallback,
)

from src.llm.validator import (
    normalize_url,
    validate_record,
)


async def fake_gemini(content: str):
    print("Fake Gemini called")

    raise Exception(
        "Gemini temporarily unavailable"
    )


async def fake_groq(content: str):
    print("Fake Groq called")

    return {
        "title": "Frontier AI",
        "description": (
            "Frontier AI is an artificial "
            "intelligence company."
        ),
        "sourceUrl": (
            "[https://frontier-ai.example]"
            "(https://frontier-ai.example)"
        ),
    }


async def fake_deepseek(content: str):
    print("Fake DeepSeek called")

    return {
        "title": "DeepSeek fallback",
        "description": "Fallback provider.",
        "sourceUrl": "https://example.com",
    }


async def extract_with_fallback(
    content: str,
    source_name: str,
):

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
        content,
        providers,
    )

    if not result["success"]:

        return {
            "success": False,
            "record": None,
            "errors": result["errors"],
        }

    extracted = result["data"]

    source_url = normalize_url(
        extracted.get("sourceUrl")
    )

    record = {
        "schemaVersion": "1.0",
        "recordType": "LLM_EXTRACTED",

        "source": {
            "name": source_name,
            "url": source_url,
        },

        "content": {
            "title": extracted.get(
                "title"
            ),
            "description": extracted.get(
                "description"
            ),
        },

        "collectedAt": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    is_valid, errors = validate_record(
        record
    )

    if not is_valid:

        return {
            "success": False,
            "record": None,
            "errors": errors,
        }

    return {
        "success": True,
        "provider": result["provider"],
        "record": record,
        "errors": [],
    }


async def main():

    result = await extract_with_fallback(
        "Frontier AI information",
        "Example Source",
    )

    print()
    print("========== FINAL RESULT ==========")

    print("SUCCESS:")
    print(result["success"])

    print()
    print("PROVIDER:")
    print(result.get("provider"))

    print()
    print("ERRORS:")
    print(result["errors"])

    print()
    print("RECORD:")
    print(result["record"])


if __name__ == "__main__":
    asyncio.run(main())