import asyncio

from src.enrichment.github import (
    GitHubClient,
)


async def main():

    client = GitHubClient()

    repository = (
        await client.get_repository(
            "https://github.com/"
            "openai/openai-python"
        )
    )

    print()
    print(
        "========== GITHUB =========="
    )

    if repository is None:

        print(
            "Repository not found"
        )

        return

    print(
        "OWNER:",
        repository.owner,
    )

    print(
        "NAME:",
        repository.name,
    )

    print(
        "URL:",
        repository.url,
    )

    print(
        "STARS:",
        repository.stars,
    )

    print(
        "DESCRIPTION:",
        repository.description,
    )

    assert repository.owner
    assert repository.name
    assert repository.url
    assert isinstance(
        repository.stars,
        int,
    )

    print()
    print(
        "GITHUB TEST: PASS"
    )


if __name__ == "__main__":
    asyncio.run(main())