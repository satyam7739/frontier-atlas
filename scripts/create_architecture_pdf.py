from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)
from reportlab.lib.units import mm


OUTPUT = "architecture.pdf"

doc = SimpleDocTemplate(
    OUTPUT,
    pagesize=A4,
    rightMargin=15 * mm,
    leftMargin=15 * mm,
    topMargin=15 * mm,
    bottomMargin=15 * mm,
)

styles = getSampleStyleSheet()

title = ParagraphStyle(
    "TitleCustom",
    parent=styles["Title"],
    alignment=TA_CENTER,
    fontSize=20,
    leading=24,
    spaceAfter=10,
)

heading = ParagraphStyle(
    "HeadingCustom",
    parent=styles["Heading2"],
    fontSize=13,
    leading=16,
    spaceBefore=8,
    spaceAfter=5,
)

body = ParagraphStyle(
    "BodyCustom",
    parent=styles["BodyText"],
    fontSize=8.5,
    leading=12,
    spaceAfter=5,
)

small = ParagraphStyle(
    "SmallCustom",
    parent=body,
    fontSize=7.5,
    leading=10,
)

story = []

story.append(
    Paragraph(
        "Frontier Atlas<br/>AI Data Engineering Architecture",
        title,
    )
)

story.append(
    Paragraph(
        "Architecture designed for the assignment requirements, "
        "with a demo implementation that can theoretically scale "
        "to 500,000+ records.",
        body,
    )
)

story.append(
    Paragraph(
        "1. End-to-End Architecture",
        heading,
    )
)

architecture = [
    ["SOURCE DISCOVERY", "Public APIs • RSS/Atom • Web pages"],
    ["ASYNC CRAWLER", "asyncio + aiohttp/httpx • bounded concurrency • rate limits"],
    ["RAW STORAGE", "Object storage / raw immutable documents"],
    ["PARSING", "HTML • JSON-LD • metadata • RSS/Atom • full text"],
    ["FRESHNESS + DEDUP", "UTC normalization • 24-hour filter • URL/content hashes"],
    ["LLM EXTRACTION", "Gemini Flash → Groq Llama 3 → DeepSeek"],
    ["ENTITY RESOLUTION", "Canonical names • deterministic normalization • mapping log"],
    ["PRIMARY DB", "PostgreSQL + unique constraints"],
    ["VECTOR / GRAPH", "pgvector + Neo4j or graph-compatible storage"],
    ["EXPORT", "JSONL • Google Sheets • analytical datasets"],
]

table = Table(
    architecture,
    colWidths=[48 * mm, 132 * mm],
)

table.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8EEF7")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]
    )
)

story.append(table)

story.append(
    Paragraph(
        "500k+ Scale Strategy",
        heading,
    )
)

story.append(
    Paragraph(
        "The crawler is stateless and horizontally scalable. "
        "At larger volumes, source URLs are placed on a distributed "
        "queue such as Kafka or SQS. Multiple crawler workers consume "
        "tasks concurrently. Raw responses are stored in object storage "
        "before downstream parsing and enrichment. This separates "
        "acquisition from processing and allows workers to scale "
        "independently without changing application logic.",
        body,
    )
)

story.append(
    Paragraph(
        "2. Reliability and Error Handling",
        heading,
    )
)

story.append(
    Paragraph(
        "HTTP 429: apply exponential backoff with random jitter, "
        "respect rate limits, and retry only transient requests. "
        "HTTP 5xx and timeout errors use bounded retries. "
        "Non-retryable HTTP errors are recorded as source failures.",
        body,
    )
)

story.append(
    Paragraph(
        "HTTP 413: large documents are not sent to the LLM as one "
        "payload. Content is divided into semantic chunks using "
        "paragraphs/headings where possible. Each chunk is processed "
        "independently and validated results are merged.",
        body,
    )
)

story.append(
    Paragraph(
        "LLM fallback: Gemini Flash is the primary provider. "
        "Persistent failure or rate limiting triggers Groq Llama 3, "
        "followed by DeepSeek. Provider failures are logged without "
        "inventing missing data.",
        body,
    )
)

story.append(PageBreak())

story.append(
    Paragraph(
        "3. Freshness, Deduplication and Data Quality",
        heading,
    )
)

story.append(
    Paragraph(
        "News and job records are retained only when a reliable "
        "publication/posting timestamp places them within the previous "
        "24 hours. ISO/RFC timestamps, metadata, RSS dates and relative "
        "expressions are normalized to UTC. If freshness cannot be "
        "reliably established, the record is excluded or flagged rather "
        "than treated as fresh.",
        body,
    )
)

story.append(
    Paragraph(
        "Deduplication uses canonical URLs, stable source identifiers, "
        "normalized entity names and content hashes. PostgreSQL unique "
        "constraints provide a final distributed safeguard. "
        "A source URL is preserved for provenance on every exported record.",
        body,
    )
)

story.append(
    Paragraph(
        "4. Storage Strategy",
        heading,
    )
)

storage = [
    ["Layer", "Technology", "Purpose"],
    ["Primary database", "PostgreSQL", "Canonical structured records and constraints"],
    ["Raw data", "S3-compatible object storage", "Immutable source documents"],
    ["Queue", "Kafka / SQS", "Distributed crawler workload"],
    ["Cache", "Redis", "Rate limiting, short-lived state, dedup assistance"],
    ["Vector", "pgvector", "Semantic search and similarity"],
    ["Graph", "Neo4j / graph layer", "Company-product-paper relationships"],
]

storage_table = Table(
    storage,
    colWidths=[35 * mm, 45 * mm, 100 * mm],
)

storage_table.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF7")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]
    )
)

story.append(storage_table)

story.append(
    Paragraph(
        "5. Protected and JavaScript-Heavy Sources",
        heading,
    )
)

story.append(
    Paragraph(
        "The crawler first prefers legitimate APIs and RSS/Atom feeds. "
        "For JavaScript-rendered public pages, Playwright Async can be "
        "used when appropriate. CAPTCHA, Cloudflare, Datadome and other "
        "security controls are not bypassed. If a source cannot be "
        "responsibly accessed, the system records the limitation and "
        "uses an appropriate public alternative where available.",
        body,
    )
)

story.append(
    Paragraph(
        "6. Entity Resolution",
        heading,
    )
)

story.append(
    Paragraph(
        "Names are normalized deterministically for comparison by "
        "lowercasing, normalizing whitespace and punctuation, and "
        "removing approved legal suffixes. Known canonical entities "
        "are maintained in a seed list. Every merge produces an "
        "Entity Mapping Log containing the raw name, canonical name, "
        "method and confidence.",
        body,
    )
)

story.append(
    Paragraph(
        "Design principle: provenance and correctness take priority "
        "over filling missing fields. The pipeline never fabricates "
        "URLs, metrics, dates or entity relationships.",
        small,
    )
)

doc.build(story)

print(f"Created {OUTPUT}")