import asyncio

from src.research.github_discovery import (
    discover_github_repository,
)


async def main():

    title = (
        "Example Paper"
    )

    result = (
        await discover_github_repository(
            title
        )
    )

    print()
    print(
        "========== GITHUB DISCOVERY TEST =========="
    )

    print(
        "RESULT:",
        result,
    )

    print()
    print(
        "GITHUB DISCOVERY TEST COMPLETE"
    )


if __name__ == "__main__":
    asyncio.run(main())