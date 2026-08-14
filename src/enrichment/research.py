import re

from src.enrichment.github import (
    GitHubClient,
    GitHubError,
)


def extract_github_url(
    value: str | None,
) -> str | None:
    """
    Extract the first GitHub repository URL
    from a string.
    """

    if not isinstance(
        value,
        str,
    ):
        return None

    # --------------------------------
    # Find GitHub URL anywhere in text
    # --------------------------------

    match = re.search(
        r"https?://github\.com/"
        r"[A-Za-z0-9_.-]+/"
        r"[A-Za-z0-9_.-]+",
        value,
        re.IGNORECASE,
    )

    if not match:
        return None

    url = match.group(0)

    # --------------------------------
    # Remove trailing .git
    # --------------------------------

    if url.endswith(
        ".git"
    ):
        url = url[:-4]

    return url


async def enrich_research_record(
    record: dict,
    github_client: GitHubClient | None = None,
) -> dict:
    """
    Enrich a research record with verified
    GitHub repository information.
    """

    if not isinstance(
        record,
        dict,
    ):
        raise TypeError(
            "record must be a dictionary"
        )

    client = (
        github_client
        if github_client is not None
        else GitHubClient()
    )

    content = record.get(
        "content"
    )

    if not isinstance(
        content,
        dict,
    ):
        content = {}

    # --------------------------------
    # Search possible fields
    # --------------------------------

    candidates = [
        content.get("githubUrl"),
        content.get("github"),
        content.get("sourceUrl"),
        content.get("description"),
        content.get("title"),
    ]

    github_url = None

    for candidate in candidates:

        github_url = extract_github_url(
            candidate
        )

        if github_url:
            break

    # --------------------------------
    # No GitHub URL
    # --------------------------------

    if not github_url:

        record["github"] = {
            "repository": None,
            "url": None,
            "stars": None,
            "verified": False,
        }

        return record

    # --------------------------------
    # Verify repository with GitHub
    # --------------------------------

    try:

        repository = (
            await client.get_repository(
                github_url
            )
        )

    except GitHubError:

        record["github"] = {
            "repository": None,
            "url": github_url,
            "stars": None,
            "verified": False,
        }

        return record

    # --------------------------------
    # Repository doesn't exist
    # --------------------------------

    if repository is None:

        record["github"] = {
            "repository": None,
            "url": github_url,
            "stars": None,
            "verified": False,
        }

        return record

    # --------------------------------
    # Verified repository
    # --------------------------------

    record["github"] = {
        "repository": (
            f"{repository.owner}/"
            f"{repository.name}"
        ),
        "url": repository.url,
        "stars": repository.stars,
        "verified": True,
    }

    return record