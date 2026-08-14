import re
from urllib.parse import urlparse

import httpx


def valid_url(
    value: str | None,
) -> bool:

    if not isinstance(
        value,
        str,
    ):
        return False

    value = value.strip()

    if not value:
        return False

    try:

        parsed = urlparse(
            value
        )

    except ValueError:

        return False

    return (
        parsed.scheme
        in (
            "http",
            "https",
        )
        and bool(
            parsed.netloc
        )
    )


def clean_text(
    value: str | None,
) -> str | None:

    if not isinstance(
        value,
        str,
    ):
        return None

    value = re.sub(
        r"\s+",
        " ",
        value,
    ).strip()

    return value or None


async def fetch_company_page(
    url: str,
) -> str | None:

    if not valid_url(
        url
    ):
        return None

    headers = {
        "User-Agent": (
            "Mozilla/5.0 "
            "(Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 "
            "Chrome/151.0 Safari/537.36"
        ),
        "Accept": (
            "text/html,"
            "application/xhtml+xml"
        ),
    }

    try:

        async with httpx.AsyncClient(
            timeout=15.0,
            follow_redirects=True,
            headers=headers,
        ) as client:

            response = await client.get(
                url
            )

            if response.status_code != 200:
                return None

            return response.text

    except Exception:

        return None


def extract_description(
    html: str,
) -> str | None:

    # Description metadata
    match = re.search(
        r'<meta[^>]+'
        r'name=["\']description["\']'
        r'[^>]+content=["\']'
        r'([^"\']+)["\']',
        html,
        re.IGNORECASE,
    )

    if match:

        return clean_text(
            match.group(1)
        )

    # OpenGraph fallback
    match = re.search(
        r'<meta[^>]+'
        r'property=["\']og:description["\']'
        r'[^>]+content=["\']'
        r'([^"\']+)["\']',
        html,
        re.IGNORECASE,
    )

    if match:

        return clean_text(
            match.group(1)
        )

    return None