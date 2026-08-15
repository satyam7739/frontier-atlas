import asyncio
import aiohttp
import feedparser
import json
import csv
import random

from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path


# ============================================================
# CONFIG
# ============================================================

OUTPUT_JSONL = Path("data/jobs.jsonl")
OUTPUT_CSV = Path("data/jobs.csv")

NOW = datetime.now(timezone.utc)
CUTOFF = NOW - timedelta(hours=24)

MAX_RETRIES = 4
TIMEOUT = 30


# ============================================================
# AI KEYWORDS
# ============================================================

AI_KEYWORDS = [
    "artificial intelligence",
    "artificial-intelligence",
    "ai engineer",
    "ai developer",
    "ai researcher",
    "ai research",
    "ai scientist",
    "machine learning",
    "machine-learning",
    "ml engineer",
    "ml developer",
    "mlops",
    "deep learning",
    "deep-learning",
    "large language model",
    "large-language-model",
    "llm",
    "generative ai",
    "generative-ai",
    "genai",
    "computer vision",
    "computer-vision",
    "natural language processing",
    "nlp",
    "data scientist",
    "data science",
    "robotics",
    "robotics engineer",
]


# ============================================================
# DATE PARSER
# ============================================================

def parse_date(value):

    if value is None:
        return None

    if isinstance(value, (int, float)):

        try:

            if value > 10_000_000_000:
                return datetime.fromtimestamp(
                    value / 1000,
                    timezone.utc
                )

            return datetime.fromtimestamp(
                value,
                timezone.utc
            )

        except Exception:
            return None

    value = str(value).strip()

    if not value:
        return None

    # ISO 8601
    try:

        dt = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if dt.tzinfo is None:
            dt = dt.replace(
                tzinfo=timezone.utc
            )

        return dt.astimezone(
            timezone.utc
        )

    except ValueError:
        pass

    # RSS / RFC date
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
        return None


def is_fresh(dt):

    return (
        dt is not None
        and CUTOFF <= dt <= NOW
    )


# ============================================================
# AI FILTER
# ============================================================

def is_ai_job(title, description=""):

    text = (
        f"{title} {description}"
    ).lower()

    return any(
        keyword in text
        for keyword in AI_KEYWORDS
    )


# ============================================================
# ROLE FAMILY
# ============================================================

def role_family(title, description=""):

    text = (
        f"{title} {description}"
    ).lower()

    if any(
        x in text
        for x in [
            "machine learning",
            "machine-learning",
            "ml engineer",
            "ai engineer",
            "artificial intelligence",
            "deep learning",
            "llm",
            "generative ai",
            "computer vision",
            "nlp",
        ]
    ):
        return "AI / Machine Learning"

    if any(
        x in text
        for x in [
            "data scientist",
            "data science",
            "data engineer",
        ]
    ):
        return "Data"

    if any(
        x in text
        for x in [
            "research scientist",
            "research engineer",
            "researcher",
        ]
    ):
        return "Research"

    if any(
        x in text
        for x in [
            "software engineer",
            "software developer",
            "backend",
            "back-end",
            "frontend",
            "front-end",
            "full stack",
            "full-stack",
            "developer",
        ]
    ):
        return "Engineering"

    if any(
        x in text
        for x in [
            "product manager",
            "product management",
        ]
    ):
        return "Product"

    if any(
        x in text
        for x in [
            "designer",
            "design",
            "ux",
            "ui",
        ]
    ):
        return "Design"

    if any(
        x in text
        for x in [
            "sales",
            "business development",
        ]
    ):
        return "Sales / Business"

    if any(
        x in text
        for x in [
            "marketing",
            "growth",
        ]
    ):
        return "Marketing"

    return "Other"


# ============================================================
# RECORD BUILDER
# ============================================================

def make_record(
    source_name,
    source_url,
    company,
    published_at,
    title,
    description="",
    remote=True,
):

    if not source_url:
        return None

    if not company:
        return None

    if not title:
        return None

    dt = parse_date(
        published_at
    )

    # STRICT 24-HOUR REQUIREMENT
    if not is_fresh(dt):
        return None

    # STRICT AI FILTER
    if not is_ai_job(
        title,
        description
    ):
        return None

    return {
        "schemaVersion": "1.0",

        "recordType": "JOB",

        "source": {
            "name": source_name,
            "url": source_url,
        },

        "content": {
            "company": company,
            "date": dt.isoformat(),
            "is_remote": bool(remote),
            "role_family": role_family(
                title,
                description
            ),
        },

        "collectedAt": NOW.isoformat(),
    }


# ============================================================
# HTTP JSON
# ============================================================

async def fetch_json(
    session,
    url,
    source_name,
    params=None,
):

    for attempt in range(
        MAX_RETRIES
    ):

        try:

            async with session.get(
                url,
                params=params,
                timeout=aiohttp.ClientTimeout(
                    total=TIMEOUT
                ),
                headers={
                    "User-Agent":
                        "frontier-atlas/1.0"
                },
            ) as response:

                if response.status == 200:

                    return await response.json(
                        content_type=None
                    )

                if response.status == 429:

                    delay = (
                        2 ** attempt
                        + random.uniform(
                            0.2,
                            1.0
                        )
                    )

                    await asyncio.sleep(
                        delay
                    )

                    continue

                if response.status >= 500:

                    delay = (
                        2 ** attempt
                        + random.uniform(
                            0.2,
                            1.0
                        )
                    )

                    await asyncio.sleep(
                        delay
                    )

                    continue

                print(
                    f"{source_name}: "
                    f"HTTP {response.status}"
                )

                return None

        except (
            aiohttp.ClientError,
            asyncio.TimeoutError,
        ) as error:

            if attempt == MAX_RETRIES - 1:

                print(
                    f"{source_name}: "
                    f"{error}"
                )

                return None

            delay = (
                2 ** attempt
                + random.uniform(
                    0.2,
                    1.0
                )
            )

            await asyncio.sleep(
                delay
            )

    return None


# ============================================================
# HTTP TEXT / RSS
# ============================================================

async def fetch_text(
    session,
    url,
    source_name,
):

    for attempt in range(
        MAX_RETRIES
    ):

        try:

            async with session.get(
                url,
                timeout=aiohttp.ClientTimeout(
                    total=TIMEOUT
                ),
                headers={
                    "User-Agent":
                        "frontier-atlas/1.0"
                },
            ) as response:

                if response.status == 200:

                    return await response.text()

                if response.status == 429:

                    delay = (
                        2 ** attempt
                        + random.uniform(
                            0.2,
                            1.0
                        )
                    )

                    await asyncio.sleep(
                        delay
                    )

                    continue

                if response.status >= 500:

                    delay = (
                        2 ** attempt
                        + random.uniform(
                            0.2,
                            1.0
                        )
                    )

                    await asyncio.sleep(
                        delay
                    )

                    continue

                print(
                    f"{source_name}: "
                    f"HTTP {response.status}"
                )

                return None

        except (
            aiohttp.ClientError,
            asyncio.TimeoutError,
        ):

            if attempt == MAX_RETRIES - 1:
                return None

            delay = (
                2 ** attempt
                + random.uniform(
                    0.2,
                    1.0
                )
            )

            await asyncio.sleep(
                delay
            )

    return None


# ============================================================
# 1. ARBEITNOW
# ============================================================

async def collect_arbeitnow(
    session
):

    data = await fetch_json(
        session,
        "https://www.arbeitnow.com/api/job-board-api",
        "Arbeitnow",
    )

    if not data:
        return []

    records = []

    for job in data.get(
        "data",
        []
    ):

        record = make_record(
            source_name="Arbeitnow",
            source_url=job.get("url"),
            company=job.get(
                "company_name"
            ),
            published_at=job.get(
                "created_at"
            ),
            title=job.get(
                "title",
                ""
            ),
            description=job.get(
                "description",
                ""
            ),
            remote=job.get(
                "remote",
                False
            ),
        )

        if record:
            records.append(
                record
            )

    return records


# ============================================================
# 2. HIMALAYAS
# ============================================================

async def collect_himalayas(
    session
):

    records = []

    for offset in range(
        0,
        200,
        20
    ):

        data = await fetch_json(
            session,
            "https://himalayas.app/jobs/api",
            "Himalayas",
            params={
                "limit": 20,
                "offset": offset,
            },
        )

        if not data:
            break

        jobs = data.get(
            "jobs",
            []
        )

        if not jobs:
            break

        for job in jobs:

            record = make_record(
                source_name="Himalayas",
                source_url=job.get(
                    "applicationLink"
                ),
                company=job.get(
                    "companyName"
                ),
                published_at=job.get(
                    "pubDate"
                ),
                title=job.get(
                    "title",
                    ""
                ),
                description=job.get(
                    "description",
                    ""
                ),
                remote=True,
            )

            if record:
                records.append(
                    record
                )

    return records


# ============================================================
# 3. JOBICY
# ============================================================

async def collect_jobicy(
    session
):

    data = await fetch_json(
        session,
        "https://jobicy.com/api/v2/remote-jobs",
        "Jobicy",
        params={
            "count": 100
        },
    )

    if not data:
        return []

    records = []

    for job in data.get(
        "jobs",
        []
    ):

        record = make_record(
            source_name="Jobicy",
            source_url=job.get(
                "url"
            ),
            company=job.get(
                "companyName"
            ),
            published_at=job.get(
                "pubDate"
            ),
            title=job.get(
                "jobTitle",
                ""
            ),
            description=job.get(
                "jobDescription",
                ""
            ),
            remote=True,
        )

        if record:
            records.append(
                record
            )

    return records


# ============================================================
# 4. REMOTE FIRST JOBS
# ============================================================

async def collect_remote_first_jobs(
    session
):

    # Official public AI RSS feed.
    url = (
        "https://remotefirstjobs.com/"
        "rss/jobs/ai.rss"
    )

    text = await fetch_text(
        session,
        url,
        "RemoteFirstJobs",
    )

    if not text:
        return []

    feed = feedparser.parse(
        text
    )

    records = []

    for entry in feed.entries:

        title = entry.get(
            "title",
            ""
        )

        description = entry.get(
            "description",
            ""
        )

        published = (
            entry.get(
                "published"
            )
            or entry.get(
                "updated"
            )
        )

        source_url = entry.get(
            "link"
        )

        company = (
            entry.get(
                "author"
            )
            or "Unknown"
        )

        # RemoteFirstJobs title often contains
        # company information. If author exists,
        # prefer it.

        if (
            company == "Unknown"
            and " - " in title
        ):

            parts = title.rsplit(
                " - ",
                1
            )

            if len(parts) == 2:
                company = parts[1].strip()

        record = make_record(
            source_name="RemoteFirstJobs",
            source_url=source_url,
            company=company,
            published_at=published,
            title=title,
            description=description,
            remote=True,
        )

        if record:
            records.append(
                record
            )

    return records


# ============================================================
# 5. WE WORK REMOTELY
# ============================================================

async def collect_we_work_remotely(
    session
):

    # Official public RSS feed.
    url = (
        "https://weworkremotely.com/"
        "remote-jobs.rss"
    )

    text = await fetch_text(
        session,
        url,
        "We Work Remotely",
    )

    if not text:
        return []

    feed = feedparser.parse(
        text
    )

    records = []

    for entry in feed.entries:

        title = entry.get(
            "title",
            ""
        )

        description = entry.get(
            "description",
            ""
        )

        published = (
            entry.get(
                "published"
            )
            or entry.get(
                "updated"
            )
        )

        source_url = entry.get(
            "link"
        )

        company = (
            entry.get(
                "author"
            )
            or "Unknown"
        )

        # Some WWR feeds use:
        # "Company: Job Title"
        if (
            company == "Unknown"
            and ":" in title
        ):

            company = (
                title.split(
                    ":",
                    1
                )[0]
                .strip()
            )

        record = make_record(
            source_name="We Work Remotely",
            source_url=source_url,
            company=company,
            published_at=published,
            title=title,
            description=description,
            remote=True,
        )

        if record:
            records.append(
                record
            )

    return records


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

        results = await asyncio.gather(

            collect_arbeitnow(
                session
            ),

            collect_himalayas(
                session
            ),

            collect_jobicy(
                session
            ),

            collect_remote_first_jobs(
                session
            ),

            collect_we_work_remotely(
                session
            ),

            return_exceptions=True,
        )

    all_records = []

    for result in results:

        if isinstance(
            result,
            Exception
        ):

            print(
                "Collector error:",
                repr(result)
            )

            continue

        all_records.extend(
            result
        )

    # ========================================================
    # DEDUPLICATION
    # ========================================================

    unique = {}

    for record in all_records:

        url = (
            record
            .get("source", {})
            .get("url")
        )

        if not url:
            continue

        unique[url] = record

    records = list(
        unique.values()
    )

    # ========================================================
    # SORT
    # ========================================================

    records.sort(
        key=lambda x:
            x["content"]["date"],
        reverse=True
    )

    # ========================================================
    # SAVE JSONL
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
    # SAVE CSV
    # ========================================================

    fields = [
        "schemaVersion",
        "recordType",
        "source.name",
        "source.url",
        "content.company",
        "content.date",
        "content.is_remote",
        "content.role_family",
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

                "content.company":
                    record[
                        "content"
                    ][
                        "company"
                    ],

                "content.date":
                    record[
                        "content"
                    ][
                        "date"
                    ],

                "content.is_remote":
                    record[
                        "content"
                    ][
                        "is_remote"
                    ],

                "content.role_family":
                    record[
                        "content"
                    ][
                        "role_family"
                    ],

                "collectedAt":
                    record[
                        "collectedAt"
                    ],
            })

    # ========================================================
    # REPORT
    # ========================================================

    source_counts = {}

    for record in records:

        source = (
            record[
                "source"
            ][
                "name"
            ]
        )

        source_counts[source] = (
            source_counts.get(
                source,
                0
            ) + 1
        )

    print()
    print("=" * 60)
    print("REAL AI JOB COLLECTION COMPLETE")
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
        "Total valid AI jobs:",
        len(records)
    )

    print()
    print("SOURCE COUNTS:")

    for source in sorted(
        source_counts
    ):

        print(
            f"  {source}: "
            f"{source_counts[source]}"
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