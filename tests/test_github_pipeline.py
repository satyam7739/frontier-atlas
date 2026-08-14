import asyncio

from src.research.github_discovery import (
    discover_github_repository,
)

from src.research.github_enrichment import (
    enrich_github_url,
)


async def main():

    title = "Example Paper"

    candidate = (
        await discover_github_repository(
            title
        )
    )

    print()
    print(
        "========== GITHUB PIPELINE TEST =========="
    )

    print(
        "CANDIDATE:",
        candidate,
    )

    if candidate is None:

        print(
            "NO CANDIDATE FOUND"
        )

        return

    enrichment = (
        await enrich_github_url(
            candidate.url
        )
    )

    print(
        "VERIFICATION:",
        enrichment,
    )

    print()
    print(
        "GITHUB PIPELINE TEST COMPLETE"
    )


if __name__ == "__main__":
    asyncio.run(main())