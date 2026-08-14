import re

from src.research.paper_fetcher import (
    PaperItem,
)


def normalize_paper_url(
    url: str,
) -> str:

    if not isinstance(
        url,
        str,
    ):
        return ""

    value = url.strip()

    if not value:
        return ""

    # --------------------------------------------------------
    # Normalize protocol
    # --------------------------------------------------------

    value = value.replace(
        "http://",
        "https://",
        1,
    )

    value = value.rstrip("/")

    value = value.lower()

    # --------------------------------------------------------
    # Normalize arXiv versions
    #
    # /abs/2608.07460
    # /abs/2608.07460v1
    # /abs/2608.07460v2
    #
    # => same canonical paper
    # --------------------------------------------------------

    match = re.search(
        r"(?:arxiv\.org/)"
        r"(?:abs|pdf)/"
        r"([0-9]{4}\.[0-9]{4,5})"
        r"(?:v\d+)?",
        value,
        re.IGNORECASE,
    )

    if match:

        paper_id = match.group(
            1
        )

        return (
            "https://arxiv.org/abs/"
            f"{paper_id}"
        )

    # --------------------------------------------------------
    # Remove common tracking parameters
    # --------------------------------------------------------

    value = re.sub(
        r"[?&](utm_[^=&]+|"
        r"source|ref)=[^&]*",
        "",
        value,
        flags=re.IGNORECASE,
    )

    value = value.rstrip(
        "?&"
    )

    return value


def normalize_title(
    title: str | None,
) -> str:

    if not isinstance(
        title,
        str,
    ):
        return ""

    value = title.lower()

    # Remove punctuation.
    value = re.sub(
        r"[^a-z0-9\s]",
        " ",
        value,
    )

    # Normalize whitespace.
    value = re.sub(
        r"\s+",
        " ",
        value,
    )

    return value.strip()


def deduplicate_papers(
    papers: list[PaperItem],
) -> list[PaperItem]:

    unique = {}

    for paper in papers:

        if not paper.paper_url:

            continue

        # ----------------------------------------------------
        # Primary identity:
        # canonical paper URL
        # ----------------------------------------------------

        url_key = normalize_paper_url(
            paper.paper_url
        )

        if not url_key:
            continue

        # ----------------------------------------------------
        # Keep the first occurrence.
        # ----------------------------------------------------

        if url_key not in unique:

            unique[url_key] = paper

    return list(
        unique.values()
    )