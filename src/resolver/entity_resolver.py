from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse


# ============================================================
# RESULT
# ============================================================

@dataclass
class ResolutionResult:
    entity_key: str
    confidence: float
    matched: bool
    reason: str


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def normalize_text(
    value: str | None,
) -> str:

    if not isinstance(
        value,
        str,
    ):
        return ""

    value = value.lower()

    value = re.sub(
        r"[^a-z0-9\s]",
        " ",
        value,
    )

    value = re.sub(
        r"\s+",
        " ",
        value,
    )

    return value.strip()


def compact_text(
    value: str | None,
) -> str:

    return re.sub(
        r"[^a-z0-9]",
        "",
        normalize_text(value),
    )


# ============================================================
# TITLE NORMALIZATION
# ============================================================

def normalize_title(
    title: str | None,
) -> str:

    value = normalize_text(
        title
    )

    # Remove common version / numbering suffixes.
    value = re.sub(
        r"\bv\d+\b",
        " ",
        value,
    )

    value = re.sub(
        r"\bversion\s+\d+\b",
        " ",
        value,
    )

    value = re.sub(
        r"\s+",
        " ",
        value,
    )

    return value.strip()


# ============================================================
# URL NORMALIZATION
# ============================================================

def normalize_url(
    url: str | None,
) -> str:

    if not isinstance(
        url,
        str,
    ):
        return ""

    url = url.strip()

    if not url:
        return ""

    try:

        parsed = urlparse(
            url
        )

    except ValueError:

        return url.lower()

    scheme = (
        parsed.scheme.lower()
    )

    netloc = (
        parsed.netloc.lower()
    )

    path = parsed.path.strip()

    # --------------------------------------------------------
    # Remove trailing slash.
    # --------------------------------------------------------

    path = path.rstrip("/")

    # --------------------------------------------------------
    # Remove .git from GitHub repositories.
    # --------------------------------------------------------

    if (
        netloc == "github.com"
        and path.endswith(".git")
    ):

        path = path[:-4]

    # --------------------------------------------------------
    # arXiv canonicalization
    #
    # /abs/2608.07460v1
    # /abs/2608.07460
    #
    # become the same canonical paper.
    # --------------------------------------------------------

    if netloc in {
        "arxiv.org",
        "export.arxiv.org",
    }:

        match = re.search(
            r"/(?:abs|pdf)/"
            r"([0-9]{4}\.[0-9]{4,5})"
            r"(?:v\d+)?",
            path,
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
    # Remove tracking query parameters.
    # --------------------------------------------------------

    query_pairs = parse_qsl(
        parsed.query,
        keep_blank_values=True,
    )

    ignored_parameters = {
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "ref",
        "source",
    }

    query_pairs = [
        (
            key,
            value,
        )
        for key, value in query_pairs
        if key.lower()
        not in ignored_parameters
    ]

    query = urlencode(
        query_pairs
    )

    return urlunparse(
        (
            scheme,
            netloc,
            path,
            "",
            query,
            "",
        )
    )


# ============================================================
# IDENTIFIERS
# ============================================================

def extract_doi(
    value: str | None,
) -> str | None:

    if not isinstance(
        value,
        str,
    ):
        return None

    match = re.search(
        r"(?:doi\.org/|doi:\s*)"
        r"(10\.\d{4,9}/"
        r"[-._;()/:A-Z0-9]+)",
        value,
        re.IGNORECASE,
    )

    if not match:
        return None

    doi = match.group(
        1
    ).rstrip(
        ".,;)"
    )

    return doi.lower()


def extract_arxiv_id(
    value: str | None,
) -> str | None:

    if not isinstance(
        value,
        str,
    ):
        return None

    match = re.search(
        r"(?:arxiv\.org/"
        r"(?:abs|pdf)/)"
        r"([0-9]{4}\.[0-9]{4,5})"
        r"(?:v\d+)?",
        value,
        re.IGNORECASE,
    )

    if not match:
        return None

    return match.group(
        1
    )


# ============================================================
# TITLE SIMILARITY
# ============================================================

def title_similarity(
    title_a: str | None,
    title_b: str | None,
) -> float:

    a = set(
        normalize_title(
            title_a
        ).split()
    )

    b = set(
        normalize_title(
            title_b
        ).split()
    )

    if not a or not b:
        return 0.0

    intersection = len(
        a & b
    )

    union = len(
        a | b
    )

    if not union:
        return 0.0

    return (
        intersection
        / union
    )


# ============================================================
# ENTITY KEY
# ============================================================

def build_entity_key(
    record: dict,
) -> str:

    source = record.get(
        "source",
        {}
    )

    content = record.get(
        "content",
        {}
    )

    if not isinstance(
        source,
        dict,
    ):

        source = {}

    if not isinstance(
        content,
        dict,
    ):

        content = {}

    source_url = (
        source.get("url")
        or content.get("paper_url")
        or content.get("sourceUrl")
    )

    title = content.get(
        "title"
    )

    # --------------------------------------------------------
    # DOI is the strongest research identity.
    # --------------------------------------------------------

    doi = extract_doi(
        source_url
    )

    if doi:

        return (
            f"doi:{doi}"
        )

    # --------------------------------------------------------
    # arXiv ID is also a strong identity.
    # --------------------------------------------------------

    arxiv_id = extract_arxiv_id(
        source_url
    )

    if arxiv_id:

        return (
            f"arxiv:{arxiv_id}"
        )

    # --------------------------------------------------------
    # Canonical URL.
    # --------------------------------------------------------

    canonical_url = normalize_url(
        source_url
    )

    if canonical_url:

        return (
            f"url:{canonical_url}"
        )

    # --------------------------------------------------------
    # Last-resort title identity.
    # --------------------------------------------------------

    normalized_title = normalize_title(
        title
    )

    if normalized_title:

        return (
            f"title:{normalized_title}"
        )

    # --------------------------------------------------------
    # No usable identity.
    # --------------------------------------------------------

    record_id = record.get(
        "recordId"
    )

    if isinstance(
        record_id,
        str,
    ) and record_id.strip():

        return (
            f"record:{record_id.strip()}"
        )

    return "unknown"


# ============================================================
# RESOLVE TWO RECORDS
# ============================================================

def resolve_records(
    record_a: dict,
    record_b: dict,
) -> ResolutionResult:

    key_a = build_entity_key(
        record_a
    )

    key_b = build_entity_key(
        record_b
    )

    # --------------------------------------------------------
    # Exact canonical identity.
    # --------------------------------------------------------

    if (
        key_a != "unknown"
        and key_a == key_b
    ):

        return ResolutionResult(
            entity_key=key_a,
            confidence=1.0,
            matched=True,
            reason="EXACT_CANONICAL_ID",
        )

    # --------------------------------------------------------
    # Extract content.
    # --------------------------------------------------------

    content_a = record_a.get(
        "content",
        {}
    )

    content_b = record_b.get(
        "content",
        {}
    )

    if not isinstance(
        content_a,
        dict,
    ):

        content_a = {}

    if not isinstance(
        content_b,
        dict,
    ):

        content_b = {}

    title_a = content_a.get(
        "title"
    )

    title_b = content_b.get(
        "title"
    )

    similarity = title_similarity(
        title_a,
        title_b,
    )

    # --------------------------------------------------------
    # Very strong title match.
    # --------------------------------------------------------

    if similarity >= 0.92:

        return ResolutionResult(
            entity_key=key_a,
            confidence=similarity,
            matched=True,
            reason="HIGH_TITLE_SIMILARITY",
        )

    # --------------------------------------------------------
    # Conservative decision.
    # --------------------------------------------------------

    return ResolutionResult(
        entity_key=key_a,
        confidence=similarity,
        matched=False,
        reason="NO_CONFIDENT_MATCH",
    )