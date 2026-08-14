from dataclasses import dataclass
import os

import httpx


@dataclass
class GitHubRepository:
    owner: str
    name: str
    url: str
    stars: int
    description: str | None = None


class GitHubError(Exception):
    """Raised when GitHub enrichment fails."""


class GitHubClient:
    """
    Small async GitHub API client used for
    research-paper repository enrichment.
    """

    API_BASE = "https://api.github.com"

    def __init__(
        self,
        token: str | None = None,
        timeout: float = 15.0,
    ):
        self.token = (
            token
            or os.getenv("GITHUB_TOKEN")
        )

        self.timeout = timeout

    def _headers(self) -> dict[str, str]:

        headers = {
            "Accept": (
                "application/vnd.github+json"
            ),
            "User-Agent": "frontier-atlas",
        }

        if self.token:
            headers["Authorization"] = (
                f"Bearer {self.token}"
            )

        return headers

    @staticmethod
    def _parse_url(
        url: str,
    ) -> tuple[str, str] | None:

        if not isinstance(
            url,
            str,
        ):
            return None

        url = url.strip()

        prefix = (
            "https://github.com/"
        )

        if not url.startswith(prefix):
            return None

        path = url[len(prefix):]

        parts = [
            part
            for part in path.split("/")
            if part
        ]

        if len(parts) < 2:
            return None

        owner = parts[0]
        name = parts[1]

        # Remove possible .git suffix.
        name = name.removesuffix(
            ".git"
        )

        if not owner or not name:
            return None

        return owner, name

    async def get_repository(
        self,
        url: str,
    ) -> GitHubRepository | None:

        parsed = self._parse_url(
            url
        )

        if parsed is None:
            return None

        owner, name = parsed

        endpoint = (
            f"{self.API_BASE}/repos/"
            f"{owner}/{name}"
        )

        try:

            async with httpx.AsyncClient(
                timeout=self.timeout,
                headers=self._headers(),
            ) as client:

                response = await client.get(
                    endpoint
                )

        except httpx.HTTPError as error:

            raise GitHubError(
                str(error)
            ) from error

        if response.status_code == 404:
            return None

        if response.status_code == 403:

            raise GitHubError(
                "GitHub API rate limit or "
                "access restriction"
            )

        if response.status_code >= 400:

            raise GitHubError(
                "GitHub API returned "
                f"HTTP {response.status_code}"
            )

        try:

            data = response.json()

        except ValueError as error:

            raise GitHubError(
                "GitHub returned invalid JSON"
            ) from error

        stars = data.get(
            "stargazers_count"
        )

        if not isinstance(
            stars,
            int,
        ):
            raise GitHubError(
                "GitHub response missing "
                "stargazers_count"
            )

        return GitHubRepository(
            owner=owner,
            name=name,
            url=data.get(
                "html_url",
                url,
            ),
            stars=stars,
            description=data.get(
                "description"
            ),
        )