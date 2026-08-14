from dataclasses import dataclass
from datetime import datetime
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET

import httpx


ARXIV_NAMESPACE = {
    "atom": "http://www.w3.org/2005/Atom",
}


@dataclass
class PaperItem:
    title: str
    authors: list[str]
    paper_url: str
    published_date: datetime | None
    summary: str
    source: str


async def fetch_papers(
    url: str,
) -> list[PaperItem]:

    headers = {
        "User-Agent": (
            "FrontierAtlas/1.0 "
            "research-ingestion"
        )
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

    root = ET.fromstring(
        response.content
    )

    papers = []

    for entry in root.findall(
        "atom:entry",
        ARXIV_NAMESPACE,
    ):

        title_element = entry.find(
            "atom:title",
            ARXIV_NAMESPACE,
        )

        summary_element = entry.find(
            "atom:summary",
            ARXIV_NAMESPACE,
        )

        published_element = entry.find(
            "atom:published",
            ARXIV_NAMESPACE,
        )

        title = (
            title_element.text.strip()
            if title_element is not None
            and title_element.text
            else ""
        )

        summary = (
            summary_element.text.strip()
            if summary_element is not None
            and summary_element.text
            else ""
        )

        published_date = None

        if (
            published_element is not None
            and published_element.text
        ):

            try:

                published_date = (
                    datetime.fromisoformat(
                        published_element.text
                        .replace(
                            "Z",
                            "+00:00",
                        )
                    )
                )

            except ValueError:

                published_date = None

        authors = []

        for author in entry.findall(
            "atom:author",
            ARXIV_NAMESPACE,
        ):

            name_element = author.find(
                "atom:name",
                ARXIV_NAMESPACE,
            )

            if (
                name_element is not None
                and name_element.text
            ):

                authors.append(
                    name_element.text.strip()
                )

        paper_url = ""

        for link in entry.findall(
            "atom:link",
            ARXIV_NAMESPACE,
        ):

            href = link.attrib.get(
                "href"
            )

            link_type = link.attrib.get(
                "type"
            )

            if (
                href
                and link_type
                == "text/html"
            ):

                paper_url = href
                break

        if not paper_url:

            for link in entry.findall(
                "atom:link",
                ARXIV_NAMESPACE,
            ):

                href = link.attrib.get(
                    "href"
                )

                if href:

                    paper_url = href
                    break

        if not title or not paper_url:

            continue

        papers.append(
            PaperItem(
                title=title,
                authors=authors,
                paper_url=paper_url,
                published_date=published_date,
                summary=summary,
                source="arXiv",
            )
        )

    return papers