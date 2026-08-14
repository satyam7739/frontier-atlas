from dataclasses import dataclass
from datetime import datetime
import json
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup


@dataclass
class ExtractedItem:
    title: str
    url: str
    published_at: datetime | None
    text: str


def _parse_datetime(
    value: str | None,
) -> datetime | None:
    """
    Parse common ISO-8601 timestamps.
    """

    if not isinstance(
        value,
        str,
    ):
        return None

    value = value.strip()

    if not value:
        return None

    try:

        return datetime.fromisoformat(
            value.replace(
                "Z",
                "+00:00",
            )
        )

    except ValueError:
        return None


def _clean_url(
    url: str,
    base_url: str,
) -> str | None:
    """
    Convert relative URLs to absolute URLs.
    """

    if not isinstance(
        url,
        str,
    ):
        return None

    url = url.strip()

    if not url:
        return None

    absolute = urljoin(
        base_url,
        url,
    )

    if not absolute.startswith(
        (
            "http://",
            "https://",
        )
    ):
        return None

    return absolute.rstrip(
        ".,;:!?)]}\"'"
    )


def _valid_title(
    title: str | None,
) -> bool:
    if not isinstance(
        title,
        str,
    ):
        return False

    title = title.strip()

    return len(title) >= 10


def _add_item(
    items: list[ExtractedItem],
    seen_urls: set[str],
    *,
    title: str | None,
    url: str | None,
    published_at: datetime | None,
    text: str | None,
) -> None:
    """
    Add a normalized item if it is usable.
    """

    if not _valid_title(title):
        return

    if not isinstance(
        url,
        str,
    ):
        return

    url = url.strip()

    if not url:
        return

    if url in seen_urls:
        return

    if not isinstance(
        text,
        str,
    ):
        text = ""

    text = text.strip()

    if not text:
        return

    items.append(
        ExtractedItem(
            title=title.strip(),
            url=url,
            published_at=published_at,
            text=text,
        )
    )

    seen_urls.add(url)


def _extract_jsonld(
    soup: BeautifulSoup,
    base_url: str,
) -> list[ExtractedItem]:

    items = []

    seen_urls: set[str] = set()

    scripts = soup.find_all(
        "script",
        type="application/ld+json",
    )

    for script in scripts:

        raw = script.string

        if not raw:
            continue

        try:

            data = json.loads(raw)

        except (
            json.JSONDecodeError,
            TypeError,
        ):

            continue

        objects = []

        if isinstance(
            data,
            list,
        ):
            objects.extend(data)

        elif isinstance(
            data,
            dict,
        ):

            graph = data.get(
                "@graph"
            )

            if isinstance(
                graph,
                list,
            ):
                objects.extend(graph)

            else:
                objects.append(data)

        for obj in objects:

            if not isinstance(
                obj,
                dict,
            ):
                continue

            item_type = obj.get(
                "@type"
            )

            if isinstance(
                item_type,
                list,
            ):
                types = item_type

            else:
                types = [
                    item_type
                ]

            normalized_types = {
                str(value).lower()
                for value in types
                if value
            }

            is_article = bool(
                normalized_types
                & {
                    "article",
                    "newsarticle",
                    "report",
                    "jobposting",
                }
            )

            if not is_article:
                continue

            title = (
                obj.get("headline")
                or obj.get("name")
                or obj.get("title")
            )

            url = (
                obj.get("url")
                or obj.get(
                    "mainEntityOfPage"
                )
            )

            if isinstance(
                url,
                dict,
            ):
                url = url.get(
                    "@id"
                )

            url = _clean_url(
                url,
                base_url,
            )

            published_at = _parse_datetime(
                obj.get(
                    "datePublished"
                )
                or obj.get(
                    "dateCreated"
                )
            )

            description = obj.get(
                "description"
            )

            body = obj.get(
                "articleBody"
            )

            text_parts = [
                value
                for value in (
                    title,
                    description,
                    body,
                )
                if isinstance(
                    value,
                    str,
                )
            ]

            text = " ".join(
                text_parts
            )

            _add_item(
                items,
                seen_urls,
                title=title,
                url=url,
                published_at=published_at,
                text=text,
            )

    return items


def _extract_meta_date(
    element,
) -> datetime | None:

    if element is None:
        return None

    # Common metadata names.
    attributes = [
        "article:published_time",
        "article:modified_time",
        "date",
        "publish-date",
        "publication-date",
        "datePublished",
    ]

    for attribute in attributes:

        tag = element.find(
            "meta",
            attrs={
                "property": attribute
            },
        )

        if tag is None:

            tag = element.find(
                "meta",
                attrs={
                    "name": attribute
                },
            )

        if tag is None:
            continue

        value = tag.get(
            "content"
        )

        parsed = _parse_datetime(
            value
        )

        if parsed:
            return parsed

    return None


def _extract_article_elements(
    soup: BeautifulSoup,
    base_url: str,
) -> list[ExtractedItem]:

    items = []

    seen_urls: set[str] = set()

    candidates = soup.find_all(
        "article"
    )

    for article in candidates:

        link = article.find(
            "a",
            href=True,
        )

        if link is None:
            continue

        url = _clean_url(
            link.get("href"),
            base_url,
        )

        if not url:
            continue

        heading = article.find(
            [
                "h1",
                "h2",
                "h3",
                "h4",
            ]
        )

        title = None

        if heading:

            title = heading.get_text(
                " ",
                strip=True,
            )

        if not title:

            title = link.get_text(
                " ",
                strip=True,
            )

        published_at = None

        time_element = article.find(
            "time"
        )

        if time_element:

            published_at = _parse_datetime(
                time_element.get(
                    "datetime"
                )
            )

        if published_at is None:

            published_at = (
                _extract_meta_date(
                    article
                )
            )

        text = article.get_text(
            " ",
            strip=True,
        )

        _add_item(
            items,
            seen_urls,
            title=title,
            url=url,
            published_at=published_at,
            text=text,
        )

    return items


def _extract_links(
    soup: BeautifulSoup,
    base_url: str,
) -> list[ExtractedItem]:

    items = []

    seen_urls: set[str] = set()

    for link in soup.find_all(
        "a",
        href=True,
    ):

        title = link.get_text(
            " ",
            strip=True,
        )

        if not _valid_title(title):
            continue

        url = _clean_url(
            link.get("href"),
            base_url,
        )

        if not url:
            continue

        # Avoid obvious navigation links.
        lower_url = url.lower()

        if any(
            value in lower_url
            for value in (
                "/tag/",
                "/tags/",
                "/category/",
                "/categories/",
                "/author/",
                "/search",
                "/login",
                "/signup",
            )
        ):
            continue

        # Look around the link for a time element.
        parent = link.parent

        published_at = None

        if parent:

            time_element = parent.find(
                "time"
            )

            if time_element:

                published_at = _parse_datetime(
                    time_element.get(
                        "datetime"
                    )
                )

        text = (
            parent.get_text(
                " ",
                strip=True,
            )
            if parent
            else title
        )

        _add_item(
            items,
            seen_urls,
            title=title,
            url=url,
            published_at=published_at,
            text=text,
        )

    return items


def extract_items(
    html: str,
    base_url: str,
) -> list[ExtractedItem]:
    """
    Extract article/job-like records from HTML.

    Extraction priority:

        1. JSON-LD
        2. article elements
        3. links

    Publication dates are never invented.
    """

    if not isinstance(
        html,
        str,
    ) or not html.strip():

        return []

    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    items = []

    # --------------------------------
    # 1. JSON-LD
    # --------------------------------

    items.extend(
        _extract_jsonld(
            soup,
            base_url,
        )
    )

    # --------------------------------
    # 2. Article elements
    # --------------------------------

    existing_urls = {
        item.url
        for item in items
    }

    article_items = (
        _extract_article_elements(
            soup,
            base_url,
        )
    )

    for item in article_items:

        if item.url not in existing_urls:

            items.append(item)

            existing_urls.add(
                item.url
            )

    # --------------------------------
    # 3. Links
    # --------------------------------

    link_items = _extract_links(
        soup,
        base_url,
    )

    for item in link_items:

        if item.url not in existing_urls:

            items.append(item)

            existing_urls.add(
                item.url
            )

    return items