from dataclasses import dataclass
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from src.ingestion.date_parser import (
    normalize_date,
)

from src.ingestion.html_cleaner import (
    HTMLCleaner,
)


@dataclass
class ParsedPage:
    url: str
    title: str | None
    description: str | None
    canonical_url: str | None
    published_at: str | None
    modified_at: str | None
    text: str


class PageParser:
    """
    Extract metadata and readable text from HTML.
    Dates are normalized to UTC ISO-8601.
    """

    @staticmethod
    def _get_meta(
        soup: BeautifulSoup,
        *,
        name: str | None = None,
        property_name: str | None = None,
    ) -> str | None:

        if name:

            tag = soup.find(
                "meta",
                attrs={
                    "name": name,
                },
            )

        else:

            tag = soup.find(
                "meta",
                attrs={
                    "property": property_name,
                },
            )

        if not tag:
            return None

        content = tag.get(
            "content"
        )

        if not isinstance(
            content,
            str,
        ):
            return None

        content = content.strip()

        return content or None

    @staticmethod
    def _get_date(
        soup: BeautifulSoup,
    ) -> tuple[str | None, str | None]:

        published = (
            PageParser._get_meta(
                soup,
                property_name=(
                    "article:published_time"
                ),
            )
            or PageParser._get_meta(
                soup,
                name="datePublished",
            )
        )

        modified = (
            PageParser._get_meta(
                soup,
                property_name=(
                    "article:modified_time"
                ),
            )
            or PageParser._get_meta(
                soup,
                name="dateModified",
            )
        )

        # Check <time datetime="...">
        if not published:

            time_tag = soup.find(
                "time",
                attrs={
                    "datetime": True,
                },
            )

            if time_tag:

                value = time_tag.get(
                    "datetime"
                )

                if isinstance(
                    value,
                    str,
                ):

                    published = value.strip()

        return (
            published,
            modified,
        )

    @staticmethod
    def parse(
        html: str,
        url: str,
        *,
        now=None,
    ) -> ParsedPage:

        if not isinstance(
            html,
            str,
        ):
            raise TypeError(
                "html must be a string"
            )

        if not isinstance(
            url,
            str,
        ) or not url.strip():

            raise ValueError(
                "url must be a non-empty string"
            )

        soup = BeautifulSoup(
            html,
            "html.parser",
        )

        # --------------------------------
        # Title
        # --------------------------------

        title = None

        if soup.title:

            title = soup.title.get_text(
                strip=True
            )

            if not title:
                title = None

        # --------------------------------
        # Description
        # --------------------------------

        description = (
            PageParser._get_meta(
                soup,
                name="description",
            )
            or PageParser._get_meta(
                soup,
                property_name="og:description",
            )
        )

        # --------------------------------
        # Canonical URL
        # --------------------------------

        canonical_url = None

        canonical = soup.find(
            "link",
            rel="canonical",
        )

        if canonical:

            href = canonical.get(
                "href"
            )

            if isinstance(
                href,
                str,
            ) and href.strip():

                canonical_url = urljoin(
                    url,
                    href.strip(),
                )

        # --------------------------------
        # Raw dates
        # --------------------------------

        raw_published_at, raw_modified_at = (
            PageParser._get_date(
                soup
            )
        )

        # --------------------------------
        # Normalize dates
        # --------------------------------

        published_at = normalize_date(
            raw_published_at,
            now=now,
        )

        modified_at = normalize_date(
            raw_modified_at,
            now=now,
        )

        # --------------------------------
        # Clean text
        # --------------------------------

        text = HTMLCleaner.extract_text(
            html
        )

        return ParsedPage(
            url=url,
            title=title,
            description=description,
            canonical_url=canonical_url,
            published_at=published_at,
            modified_at=modified_at,
            text=text,
        )