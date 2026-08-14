import re
from dataclasses import dataclass
from urllib.parse import quote

import httpx


# ============================================================
# DATA MODEL
# ============================================================

@dataclass
class GitHubCandidate:
    repository: str
    url: str


# ============================================================
# STOP WORDS
# ============================================================

STOP_WORDS = {
    "a",
    "an",
    "and",
    "the",
    "of",
    "for",
    "to",
    "in",
    "on",
    "with",
    "via",
    "using",
    "based",
    "from",
    "by",
    "is",
    "are",
    "was",
    "were",
    "this",
    "that",
    "new",
    "towards",
    "through",
    "into",
    "than",
    "their",
    "our",
    "your",
}


RESEARCH_KEYWORDS = {
    "paper",
    "code",
    "implementation",
    "research",
    "official",
    "llm",
    "model",
    "models",
    "dataset",
    "datasets",
    "benchmark",
    "training",
    "pytorch",
    "transformers",
}


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def normalize_text(
    value: str,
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


def tokens(
    value: str,
) -> set[str]:

    return {
        word
        for word in normalize_text(
            value
        ).split()
        if len(word) >= 3
        and word not in STOP_WORDS
    }


def compact_text(
    value: str,
) -> str:

    if not isinstance(
        value,
        str,
    ):
        return ""

    return re.sub(
        r"[^a-z0-9]",
        "",
        value.lower(),
    )


# ============================================================
# SCORING
# ============================================================

def similarity_score(
    paper_title: str,
    candidate_text: str,
) -> float:

    paper_tokens = tokens(
        paper_title
    )

    candidate_tokens = tokens(
        candidate_text
    )

    if (
        not paper_tokens
        or not candidate_tokens
    ):
        return 0.0

    overlap = (
        paper_tokens
        & candidate_tokens
    )

    return (
        len(overlap)
        / len(paper_tokens)
    )


def keyword_score(
    paper_title: str,
    candidate_text: str,
) -> float:

    paper_tokens = tokens(
        paper_title
    )

    candidate_normalized = normalize_text(
        candidate_text
    )

    if not paper_tokens:
        return 0.0

    matches = 0

    for token in paper_tokens:

        if token in candidate_normalized:
            matches += 1

    return (
        matches
        / len(paper_tokens)
    )


# ============================================================
# ARXIV ID
# ============================================================

def extract_arxiv_id(
    paper_url: str | None,
) -> str | None:

    if not isinstance(
        paper_url,
        str,
    ):
        return None

    value = paper_url.strip()

    if not value:
        return None

    match = re.search(
        r"arxiv\.org/"
        r"(?:abs|pdf)/"
        r"([0-9]{4}\.[0-9]{4,5})"
        r"(?:v\d+)?",
        value,
        re.IGNORECASE,
    )

    if not match:
        return None

    return match.group(1)


# ============================================================
# GITHUB SEARCH
# ============================================================

async def github_search(
    query: str,
    token: str | None = None,
) -> list[dict]:

    url = (
        "https://api.github.com/search/"
        "repositories"
        f"?q={quote(query)}"
        "&per_page=20"
        "&sort=stars"
        "&order=desc"
    )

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

    try:

        async with httpx.AsyncClient(
            timeout=20.0,
            follow_redirects=True,
            headers=headers,
        ) as client:

            response = await client.get(
                url
            )

    except httpx.HTTPError:

        return []

    if response.status_code != 200:

        return []

    try:

        data = response.json()

    except Exception:

        return []

    items = data.get(
        "items",
        [],
    )

    if not isinstance(
        items,
        list,
    ):
        return []

    return items


# ============================================================
# SEARCH QUERY BUILDER
# ============================================================

def build_search_queries(
    title: str,
    paper_url: str | None = None,
) -> list[str]:

    normalized_title = normalize_text(
        title
    )

    title_words = [
        word
        for word in normalized_title.split()
        if word not in STOP_WORDS
        and len(word) >= 3
    ]

    queries = []

    # 1. Exact paper title
    if title.strip():

        queries.append(
            f'"{title.strip()}"'
        )

    # 2. First distinctive words
    if len(title_words) >= 4:

        queries.append(
            '"'
            + " ".join(
                title_words[:4]
            )
            + '"'
        )

    elif len(title_words) >= 2:

        queries.append(
            '"'
            + " ".join(
                title_words[:2]
            )
            + '"'
        )

    # 3. First distinctive term
    if title_words:

        queries.append(
            title_words[0]
        )

    # 4. arXiv ID
    arxiv_id = extract_arxiv_id(
        paper_url
    )

    if arxiv_id:

        queries.append(
            arxiv_id
        )

    # Remove duplicates
    return list(
        dict.fromkeys(
            query
            for query in queries
            if query
        )
    )


# ============================================================
# CANDIDATE SCORING
# ============================================================

def score_candidate(
    title: str,
    item: dict,
    arxiv_id: str | None = None,
) -> float:

    repo_name = (
        item.get(
            "name"
        )
        or ""
    )

    full_name = (
        item.get(
            "full_name"
        )
        or ""
    )

    description = (
        item.get(
            "description"
        )
        or ""
    )

    homepage = (
        item.get(
            "homepage"
        )
        or ""
    )

    topics = item.get(
        "topics",
        [],
    )

    if not isinstance(
        topics,
        list,
    ):
        topics = []

    topic_text = " ".join(
        str(topic)
        for topic in topics
    )

    name_score = similarity_score(
        title,
        repo_name,
    )

    full_name_score = similarity_score(
        title,
        full_name,
    )

    description_score = similarity_score(
        title,
        description,
    )

    name_keyword_score = keyword_score(
        title,
        repo_name,
    )

    description_keyword_score = (
        keyword_score(
            title,
            description,
        )
    )

    topic_score = keyword_score(
        title,
        topic_text,
    )

    # --------------------------------------------------------
    # Exact repository-name containment
    # --------------------------------------------------------

    title_compact = compact_text(
        title
    )

    repo_compact = compact_text(
        repo_name
    )

    exact_name = 0.0

    if (
        repo_compact
        and repo_compact in title_compact
    ):

        exact_name = 1.0

    # --------------------------------------------------------
    # arXiv bonus
    # --------------------------------------------------------

    arxiv_bonus = 0.0

    combined = (
        f"{repo_name} "
        f"{full_name} "
        f"{description} "
        f"{homepage} "
        f"{topic_text}"
    ).lower()

    if (
        arxiv_id
        and arxiv_id.lower()
        in combined
    ):

        arxiv_bonus = 0.25

    # --------------------------------------------------------
    # Research/code bonus
    # --------------------------------------------------------

    keyword_hits = sum(
        1
        for word in RESEARCH_KEYWORDS
        if word in combined
    )

    research_bonus = min(
        keyword_hits * 0.02,
        0.12,
    )

    # --------------------------------------------------------
    # Final score
    # --------------------------------------------------------

    score = max(
        exact_name,
        name_score,
        full_name_score * 0.90,
        description_score * 0.75,
        name_keyword_score * 0.95,
        description_keyword_score * 0.65,
        topic_score * 0.60,
    )

    score += research_bonus
    score += arxiv_bonus

    return min(
        score,
        1.0,
    )


# ============================================================
# DISCOVERY
# ============================================================

async def discover_github_repository(
    title: str,
    token: str | None = None,
    paper_url: str | None = None,
) -> GitHubCandidate | None:

    if not isinstance(
        title,
        str,
    ):
        return None

    title = title.strip()

    if not title:
        return None

    # --------------------------------------------------------
    # Build queries
    # --------------------------------------------------------

    queries = build_search_queries(
        title,
        paper_url=paper_url,
    )

    if not queries:
        return None

    # --------------------------------------------------------
    # Search all queries
    # --------------------------------------------------------

    candidates = []

    seen = set()

    for query in queries:

        items = await github_search(
            query,
            token=token,
        )

        for item in items:

            full_name = item.get(
                "full_name"
            )

            html_url = item.get(
                "html_url"
            )

            if (
                not full_name
                or not html_url
            ):
                continue

            key = full_name.lower()

            if key in seen:
                continue

            seen.add(key)

            candidates.append(
                item
            )

    if not candidates:
        return None

    # --------------------------------------------------------
    # GUARANTEED EXACT REPOSITORY-NAME MATCH
    #
    # This preserves the known-good CreativeInstruct case.
    # --------------------------------------------------------

    title_compact = compact_text(
        title
    )

    for item in candidates:

        full_name = item.get(
            "full_name"
        )

        html_url = item.get(
            "html_url"
        )

        repo_name = (
            item.get(
                "name"
            )
            or ""
        )

        if (
            not full_name
            or not html_url
            or not repo_name
        ):
            continue

        repo_compact = compact_text(
            repo_name
        )

        if (
            repo_compact
            and repo_compact in title_compact
        ):

            return GitHubCandidate(
                repository=full_name,
                url=html_url,
            )

    # --------------------------------------------------------
    # SCORE CANDIDATES
    # --------------------------------------------------------

    arxiv_id = extract_arxiv_id(
        paper_url
    )

    best_item = None
    best_score = 0.0

    for item in candidates:

        full_name = item.get(
            "full_name"
        )

        html_url = item.get(
            "html_url"
        )

        if (
            not full_name
            or not html_url
        ):
            continue

        score = score_candidate(
            title,
            item,
            arxiv_id=arxiv_id,
        )

        if score > best_score:

            best_score = score

            best_item = (
                full_name,
                html_url,
            )

    # --------------------------------------------------------
    # No candidate
    # --------------------------------------------------------

    if best_item is None:
        return None

    # --------------------------------------------------------
    # Conservative threshold
    # --------------------------------------------------------

    if best_score < 0.30:
        return None

    return GitHubCandidate(
        repository=best_item[0],
        url=best_item[1],
    )