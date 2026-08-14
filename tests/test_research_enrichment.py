import asyncio

from src.enrichment.github import (
    GitHubClient,
)

from src.enrichment.research import (
    enrich_research_record,
)


async def main():

    record = {
        "recordId": "research-test-001",

        "schemaVersion": "1.0",

        "recordType": "RESEARCH",

        "source": {
            "name": "Example Research",
            "url": (
                "https://example.com/paper"
            ),
        },

        "content": {
            "title": (
                "Example AI Research"
            ),

            "description": (
                "Research implementation: "
                "https://github.com/"
                "openai/openai-python"
            ),
        },

        "llm": {
            "provider": "Groq",
        },

        "processing": {
            "status": "VALIDATED",
        },

        "collectedAt": (
            "2026-08-11T00:00:00+00:00"
        ),
    }

    client = GitHubClient()

    enriched = (
        await enrich_research_record(
            record,
            client,
        )
    )

    print()
    print(
        "========== RESEARCH ENRICHMENT =========="
    )

    print(
        "GITHUB:",
        enriched.get(
            "github"
        ),
    )

    github = enriched.get(
        "github"
    )

    assert isinstance(
        github,
        dict,
    )

    assert (
        github["verified"]
        is True
    )

    assert github["url"]

    assert isinstance(
        github["stars"],
        int,
    )

    assert github["stars"] >= 0

    print()
    print(
        "RESEARCH ENRICHMENT TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())