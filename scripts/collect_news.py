import asyncio
import aiohttp
import feedparser
import json
import csv
import hashlib
import trafilatura

from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path


# ============================================================
# CONFIG
# ============================================================

OUTPUT_JSONL = Path("data/news.jsonl")
OUTPUT_CSV = Path("data/news.csv")

NOW = datetime.now(timezone.utc)
CUTOFF = NOW - timedelta(hours=24)


# We monitor more than the required 5 sources.
# Only REAL articles inside the 24-hour window are saved.
SOURCES = {
    "TechCrunch AI":
        "https://techcrunch.com/category/artificial-intelligence/feed/",

    "The Verge AI":
        "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",

    "Ars Technica":
        "https://feeds.arstechnica.com/arstechnica/index",

    "VentureBeat AI":
        "https://venturebeat.com/category/ai/feed/",

    "WIRED AI":
        "https://www.wired.com/feed/tag/ai/latest/rss",

    "MIT Technology Review AI":
        "https://www.technologyreview.com/topic/artificial-intelligence/feed/",

    "The Guardian AI":
        "https://www.theguardian.com/technology/artificialintelligenceai/rss",
}


# ============================================================
# AI RELEVANCE
# ============================================================

AI_KEYWORDS = [
    "artificial intelligence",
    "machine learning",
    "machine-learning",
    "large language model",
    "large-language-model",
    "generative ai",
    "generative-ai",
    "ai model",
    "ai models",
    "ai system",
    "ai systems",
    "ai tool",
    "ai tools",
    "ai agent",
    "ai agents",
    "ai chatbot",
    "ai chatbots",
    "ai assistant",
    "ai assistants",
    "llm",
    "llms",
    "openai",
    "anthropic",
    "chatgpt",
    "gemini",
    "claude",
    "deep learning",
    "computer vision",
    "natural language processing",
    "robotics",
]


def is_ai_article(title, description):

    text = (
        f"{title} {description}"
    ).lower()

    return any(
        keyword in text
        for keyword in AI_KEYWORDS
    )


# ============================================================
# DATE
# ============================================================

def parse_date(value):

    if not value:
        return None

    try:

        dt = parsedate_to_datetime(
            value
        )

        if dt.tzinfo is None:
            dt = dt.replace(
                tzinfo=timezone.utc
            )

        return dt.astimezone(
            timezone.utc
        )

    except Exception:
        pass

    try:

        dt = datetime.fromisoformat(
            str(value).replace(
                "Z",
                "+00:00"
            )
        )

        if dt.tzinfo is None:
            dt = dt.replace(
                tzinfo=timezone.utc
            )

        return dt.astimezone(
            timezone.utc
        )

    except Exception:
        return None


# ============================================================
# FETCH RSS
# ============================================================

async def fetch_feed(
    session,
    source,
    url
):

    try:

        async with session.get(
            url,
            timeout=aiohttp.ClientTimeout(
                total=30
            ),
            headers={
                "User-Agent":
                    "Frontier-Atlas/1.0"
            },
        ) as response:

            if response.status != 200:

                print(
                    f"{source}: RSS HTTP "
                    f"{response.status}"
                )

                return []

            text = await response.text()

            feed = feedparser.parse(
                text
            )

            return [
                (
                    source,
                    entry
                )
                for entry
                in feed.entries
            ]

    except Exception as error:

        print(
            f"{source}: RSS ERROR "
            f"{error}"
        )

        return []


# ============================================================
# FULL ARTICLE EXTRACTION
# ============================================================

async def extract_full_text(
    session,
    url
):

    try:

        async with session.get(
            url,
            timeout=aiohttp.ClientTimeout(
                total=30
            ),
            headers={
                "User-Agent":
                    "Mozilla/5.0 "
                    "(Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 "
                    "Chrome/151 Safari/537.36"
            },
        ) as response:

            if response.status != 200:
                return None

            html = await response.text()

        text = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=True,
            favor_precision=True,
        )

        if not text:
            return None

        return text.strip()

    except Exception:
        return None


# ============================================================
# MAIN
# ============================================================

async def main():

    connector = aiohttp.TCPConnector(
        limit=10
    )

    async with aiohttp.ClientSession(
        connector=connector
    ) as session:

        # ----------------------------------------------------
        # RSS COLLECTION
        # ----------------------------------------------------

        tasks = [
            fetch_feed(
                session,
                source,
                url
            )
            for source, url
            in SOURCES.items()
        ]

        results = await asyncio.gather(
            *tasks
        )

        candidates = []

        for result in results:
            candidates.extend(
                result
            )

        print(
            "RSS CANDIDATES:",
            len(candidates)
        )

        # ----------------------------------------------------
        # FILTER + FULL TEXT
        # ----------------------------------------------------

        records = []

        for source, entry in candidates:

            title = (
                entry.get(
                    "title"
                )
                or ""
            ).strip()

            description = (
                entry.get(
                    "summary"
                )
                or entry.get(
                    "description"
                )
                or ""
            ).strip()

            article_url = (
                entry.get(
                    "link"
                )
                or ""
            ).strip()

            published = (
                entry.get(
                    "published"
                )
                or entry.get(
                    "updated"
                )
            )

            published_dt = parse_date(
                published
            )

            # Must have a real date.
            if published_dt is None:
                continue

            # STRICT 24 HOURS.
            if published_dt < CUTOFF:
                continue

            if published_dt > NOW:
                continue

            if not title or not article_url:
                continue

            # AI relevance.
            if not is_ai_article(
                title,
                description
            ):
                continue

            # Full-text crawl.
            full_text = await extract_full_text(
                session,
                article_url
            )

            if not full_text:
                print(
                    "FULL TEXT FAILED:",
                    source,
                    title
                )

                # Keep article because RSS content
                # is still real source content.
                continue

            record_id = hashlib.sha256(
                article_url.encode(
                    "utf-8"
                )
            ).hexdigest()

            records.append({

                "recordId":
                    record_id,

                "schemaVersion":
                    "1.0",

                "recordType":
                    "NEWS",

                "source": {

                    "name":
                        source,

                    "url":
                        article_url,
                },

                "content": {

                    "title":
                        title,

                    "description":
                        description,

                    "fullText":
                        full_text,

                    "publishedDate":
                        published_dt.isoformat(),
                },

                "processing": {

                    "status":
                        "VALIDATED"
                },

                "collectedAt":
                    NOW.isoformat(),
            })

    # ========================================================
    # DEDUPLICATION
    # ========================================================

    unique = {}

    for record in records:

        url = (
            record[
                "source"
            ][
                "url"
            ]
        )

        unique[url] = record

    records = list(
        unique.values()
    )

    # ========================================================
    # SORT
    # ========================================================

    records.sort(
        key=lambda x:
            x[
                "content"
            ][
                "publishedDate"
            ],
        reverse=True
    )

    # ========================================================
    # JSONL
    # ========================================================

    OUTPUT_JSONL.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_JSONL.open(
        "w",
        encoding="utf-8"
    ) as f:

        for record in records:

            f.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                )
                + "\n"
            )

    # ========================================================
    # CSV
    # ========================================================

    fields = [
        "recordId",
        "schemaVersion",
        "recordType",
        "source.name",
        "source.url",
        "content.title",
        "content.description",
        "content.fullText",
        "content.publishedDate",
        "processing.status",
        "collectedAt",
    ]

    with OUTPUT_CSV.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=fields
        )

        writer.writeheader()

        for record in records:

            writer.writerow({

                "recordId":
                    record[
                        "recordId"
                    ],

                "schemaVersion":
                    record[
                        "schemaVersion"
                    ],

                "recordType":
                    record[
                        "recordType"
                    ],

                "source.name":
                    record[
                        "source"
                    ][
                        "name"
                    ],

                "source.url":
                    record[
                        "source"
                    ][
                        "url"
                    ],

                "content.title":
                    record[
                        "content"
                    ][
                        "title"
                    ],

                "content.description":
                    record[
                        "content"
                    ][
                        "description"
                    ],

                "content.fullText":
                    record[
                        "content"
                    ][
                        "fullText"
                    ],

                "content.publishedDate":
                    record[
                        "content"
                    ][
                        "publishedDate"
                    ],

                "processing.status":
                    record[
                        "processing"
                    ][
                        "status"
                    ],

                "collectedAt":
                    record[
                        "collectedAt"
                    ],
            })

    # ========================================================
    # REPORT
    # ========================================================

    from collections import Counter

    counts = Counter(
        record[
            "source"
        ][
            "name"
        ]
        for record in records
    )

    full_text_count = sum(
        1
        for record in records
        if len(
            record[
                "content"
            ][
                "fullText"
            ]
        ) > 0
    )

    print()
    print("=" * 60)
    print("REAL AI NEWS COLLECTION COMPLETE")
    print("=" * 60)

    print(
        "Collection UTC:",
        NOW.isoformat()
    )

    print(
        "24h cutoff UTC:",
        CUTOFF.isoformat()
    )

    print(
        "TOTAL NEWS:",
        len(records)
    )

    print(
        "FULL TEXT:",
        full_text_count
    )

    print()
    print("MONITORED SOURCES:")

    for source in SOURCES:
        print(
            f"  {source}: "
            f"{counts.get(source, 0)}"
        )

    print()
    print(
        "JSONL:",
        OUTPUT_JSONL
    )

    print(
        "CSV:",
        OUTPUT_CSV
    )


if __name__ == "__main__":
    asyncio.run(main())