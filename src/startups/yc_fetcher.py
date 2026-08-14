from dataclasses import dataclass
import json
import re

import httpx


YC_BASE_URL = (
    "https://www.ycombinator.com"
)


@dataclass
class YCStartup:
    name: str
    url: str | None
    description: str | None
    batch: str | None
    location: str | None
    industries: list[str]
    source_url: str


async def fetch_yc_page(
    page: int = 1,
) -> str:

    url = (
        f"{YC_BASE_URL}/companies"
        f"?page={page}"
    )

    headers = {
        "User-Agent": (
            "Mozilla/5.0 "
            "(Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 "
            "(KHTML, like Gecko) "
            "Chrome/151.0 Safari/537.36"
        ),
        "Accept": "text/html,"
        "application/xhtml+xml,"
        "application/xml;q=0.9,"
        "*/*;q=0.8",
        "Accept-Language": (
            "en-US,en;q=0.9"
        ),
    }

    async with httpx.AsyncClient(
        timeout=30.0,
        follow_redirects=True,
        headers=headers,
    ) as client:

        response = await client.get(
            url
        )

        response.raise_for_status()

        return response.text


def _clean(
    value,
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


def _walk_json(
    value,
):

    if isinstance(
        value,
        dict,
    ):

        yield value

        for child in value.values():

            yield from _walk_json(
                child
            )

    elif isinstance(
        value,
        list,
    ):

        for child in value:

            yield from _walk_json(
                child
            )


def parse_yc_page(
    html: str,
    source_url: str,
) -> list[YCStartup]:

    startups = []

    # --------------------------------
    # Look for Next.js / embedded JSON
    # --------------------------------

    json_matches = re.findall(
        r'<script[^>]+'
        r'id="__NEXT_DATA__"[^>]*>'
        r'(.*?)'
        r'</script>',
        html,
        flags=re.IGNORECASE
        | re.DOTALL,
    )

    for raw_json in json_matches:

        try:

            data = json.loads(
                raw_json
            )

        except (
            json.JSONDecodeError,
            TypeError,
        ):

            continue

        for obj in _walk_json(
            data
        ):

            name = _clean(
                obj.get("name")
            )

            website = (
                _clean(
                    obj.get("website")
                )
                or _clean(
                    obj.get("url")
                )
            )

            description = _clean(
                obj.get("description")
            )

            batch = _clean(
                obj.get("batch")
            )

            location = _clean(
                obj.get("location")
            )

            if not name:
                continue

            # We only accept objects that
            # look like company records.
            if not (
                website
                or description
                or batch
                or location
            ):
                continue

            startup_url = None

            slug = _clean(
                obj.get("slug")
            )

            if slug:

                startup_url = (
                    f"{YC_BASE_URL}/companies/"
                    f"{slug}"
                )

            startups.append(
                YCStartup(
                    name=name,
                    url=startup_url,
                    description=description,
                    batch=batch,
                    location=location,
                    industries=[],
                    source_url=source_url,
                )
            )

    # --------------------------------
    # HTML fallback
    # --------------------------------

    if not startups:

        # Extract company-style URLs
        # directly from the HTML.
        matches = re.findall(
            r'href=["\']'
            r'(/companies/'
            r'[^"\']+)'
            r'["\']',
            html,
            flags=re.IGNORECASE,
        )

        seen = set()

        for href in matches:

            if href in seen:
                continue

            seen.add(href)

            slug = (
                href
                .rstrip("/")
                .split("/")[-1]
            )

            if not slug:
                continue

            startups.append(
                YCStartup(
                    name=slug.replace(
                        "-",
                        " ",
                    ).title(),
                    url=(
                        f"{YC_BASE_URL}"
                        f"{href}"
                    ),
                    description=None,
                    batch=None,
                    location=None,
                    industries=[],
                    source_url=source_url,
                )
            )

    # --------------------------------
    # Deduplicate
    # --------------------------------

    unique = {}

    for startup in startups:

        key = (
            startup.url
            or startup.name.lower()
        )

        unique[key] = startup

    return list(
        unique.values()
    )