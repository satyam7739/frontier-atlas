# Frontier Atlas

Frontier Atlas is a fault-tolerant AI data ingestion and enrichment
pipeline designed for startup, product, research-paper, AI-news, and
AI-job intelligence.

The project demonstrates asynchronous acquisition, structured extraction,
LLM fallback, freshness validation, GitHub enrichment, deduplication,
entity resolution, and an architecture designed to scale to 500,000+
records through infrastructure scaling.

## Assignment Coverage

### Phase I: Bulk Data Acquisition

Current validated datasets:

| Dataset | Records |
|---|---:|
| Startups | 6,066 |
| Products | 1,200 |
| Research Papers | 2,349 |
| Verified GitHub repository matches | 533 |
| GitHub records with verified stars | 528 |

The minimum required thresholds for startups, products, and research
papers are exceeded.

Research-paper GitHub repositories and star counts are recorded only
when they can be legitimately verified. Missing information is not
fabricated.

## Architecture

See `architecture.pdf` for the complete technical architecture.

The architecture covers:

- 500k+ horizontal scaling
- asynchronous crawling
- distributed work queues
- HTTP 413 handling
- HTTP 429 handling
- exponential backoff and jitter
- timeout and 5xx retry handling
- 24-hour freshness enforcement
- URL/content deduplication
- PostgreSQL primary storage
- pgvector semantic storage
- graph storage
- LLM fallback
- semantic payload chunking
- entity resolution
- protected and JavaScript-heavy source strategy

## LLM Pipeline

The extraction pipeline uses a multi-tier fallback architecture:

1. Gemini Flash
2. Groq Llama
3. DeepSeek

Large inputs are chunked before LLM processing to avoid context/payload
overflow.

Provider failures are handled without fabricating missing information.

## Data Quality

Every record preserves source provenance where available.

The pipeline:

- normalizes timestamps to UTC
- enforces the 24-hour freshness window for news and jobs
- canonicalizes URLs
- performs duplicate detection
- preserves legitimate source URLs
- leaves unavailable fields unresolved
- avoids fabricated URLs, metrics, dates, and relationships

## GitHub Enrichment

Research papers are correlated with GitHub repositories where a legitimate
match can be verified.

Current validated enrichment:

- 2,349 research papers
- 533 verified GitHub repository matches
- 528 records with verified GitHub star counts

## Entity Resolution

Startup and product names are normalized into canonical forms.

Examples include normalization of:

- whitespace
- punctuation
- capitalization
- approved legal suffixes

The resolver maintains mapping information between raw and canonical
entity names.

## News and Jobs

The pipeline is configured for five AI news sources and five AI job boards.

News and job records are retained only when their publication/posting
timestamp can be reliably established within the previous 24 hours.

Sources that return HTTP 403/429 or otherwise block automated access are
not bypassed. The system records the failure and can use legitimate
public feeds or alternative access mechanisms where available.

## Project Structure

```text
frontier-atlas/
├── data/
├── docs/
├── scripts/
├── src/
│   ├── crawler/
│   ├── enrichment/
│   ├── ingestion/
│   ├── llm/
│   ├── products/
│   ├── research/
│   ├── resolver/
│   ├── startups/
│   ├── storage/
│   └── utils/
├── tests/
├── architecture.pdf
├── main.py
├── pytest.ini
├── requirements.txt
└── README.md