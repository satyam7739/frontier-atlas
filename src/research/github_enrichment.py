import re
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx


@dataclass
class GitHubEnrichment:
    repository: str | None
    url: str | None
    stars: int | None
    verified: bool


GITHUB_RE = re.compile(
    r"https?://github\.com/"
    r"([^/\s]+)/([^/\s#?]+)",
    re.IGNORECASE,
)


def extract_github_url(
    text: str,
) -> str | None:

    if not isinstance(
        text,
        str,
    ):
        return None

    match = GITHUB_RE.search(
        text
    )

    if not match:
        return None

    owner = match.group(1)
    repo = match.group(2)

    repo = repo.rstrip(
        ".,;:!?\"'"
    )

    if not owner or not repo:
        return None

    return (
        f"https://github.com/"
        f"{owner}/{repo}"
    )


def parse_repository(
    url: str | None,
) -> str | None:

    if not isinstance(
        url,
        str,
    ):
        return None

    if not url.strip():
        return None

    try:

        parsed = urlparse(
            url.strip()
        )

    except ValueError:

        return None

    if (
        parsed.scheme.lower()
        not in {
            "http",
            "https",
        }
    ):

        return None

    if (
        parsed.netloc.lower()
        != "github.com"
    ):

        return None

    parts = [
        part.strip()
        for part in parsed.path.split("/")
        if part.strip()
    ]

    if len(parts) < 2:
        return None

    owner = parts[0]
    repo = parts[1]

    repo = repo.rstrip(
        ".,;:!?\"'"
    )

    if not owner or not repo:
        return None

    return (
        f"{owner}/{repo}"
    )


def _headers(
    token: str | None,
) -> dict[str, str]:

    headers = {
        "Accept": (
            "application/vnd.github+json"
        ),
        "User-Agent": (
            "FrontierAtlas/1.0"
        ),
        "X-GitHub-Api-Version": (
            "2022-11-28"
        ),
    }

    if token:

        headers["Authorization"] = (
            f"Bearer {token}"
        )

    return headers


async def verify_repository(
    repository: str,
    token: str | None = None,
) -> GitHubEnrichment:

    if not repository:

        return GitHubEnrichment(
            repository=None,
            url=None,
            stars=None,
            verified=False,
        )

    github_url = (
        "https://github.com/"
        f"{repository}"
    )

    api_url = (
        "https://api.github.com/repos/"
        f"{repository}"
    )

    try:

        async with httpx.AsyncClient(
            timeout=20.0,
            follow_redirects=True,
            headers=_headers(token),
        ) as client:

            response = await client.get(
                api_url
            )

    except httpx.TimeoutException:

        return GitHubEnrichment(
            repository=repository,
            url=github_url,
            stars=None,
            verified=False,
        )

    except httpx.HTTPError:

        return GitHubEnrichment(
            repository=repository,
            url=github_url,
            stars=None,
            verified=False,
        )

    # --------------------------------
    # Repository does not exist
    # --------------------------------

    if response.status_code == 404:

        return GitHubEnrichment(
            repository=repository,
            url=github_url,
            stars=None,
            verified=False,
        )

    # --------------------------------
    # Authentication / rate limiting
    # --------------------------------

    if response.status_code in {
        401,
        403,
        429,
    }:

        return GitHubEnrichment(
            repository=repository,
            url=github_url,
            stars=None,
            verified=False,
        )

    # --------------------------------
    # Other unexpected responses
    # --------------------------------

    if response.status_code != 200:

        return GitHubEnrichment(
            repository=repository,
            url=github_url,
            stars=None,
            verified=False,
        )

    # --------------------------------
    # Parse response
    # --------------------------------

    try:

        data = response.json()

    except ValueError:

        return GitHubEnrichment(
            repository=repository,
            url=github_url,
            stars=None,
            verified=False,
        )

    stars = data.get(
        "stargazers_count"
    )

    if not isinstance(
        stars,
        int,
    ):

        stars = None

    return GitHubEnrichment(
        repository=repository,
        url=github_url,
        stars=stars,
        verified=True,
    )


async def enrich_github_url(
    github_url: str | None,
    token: str | None = None,
) -> GitHubEnrichment:

    repository = parse_repository(
        github_url
    )

    if repository is None:

        return GitHubEnrichment(
            repository=None,
            url=None,
            stars=None,
            verified=False,
        )

    return await verify_repository(
        repository,
        token=token,
    )