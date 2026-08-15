import json
import csv
import re
import time
import requests

from pathlib import Path
from urllib.parse import urlparse


INPUT = Path("data/products_final.jsonl")
OUTPUT_JSONL = Path("data/products_final_priced.jsonl")
OUTPUT_CSV = Path("data/products.csv")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/151 Safari/537.36"
    )
}

PRICE_PATTERNS = {
    "FREE": [
        r"\bfree forever\b",
        r"\bfree plan\b",
        r"\bfree tier\b",
        r"\bno cost\b",
    ],
    "FREEMIUM": [
        r"\bfree to start\b",
        r"\bfree version\b",
        r"\bfree plan\b.*\bpaid\b",
        r"\bfreemium\b",
        r"\bfree\b.*\bpro plan\b",
        r"\bfree\b.*\bpremium\b",
    ],
    "ENTERPRISE": [
        r"\benterprise pricing\b",
        r"\benterprise plan\b",
        r"\bcontact sales\b",
        r"\bcustom pricing\b",
        r"\btalk to sales\b",
    ],
    "PAID": [
        r"\bpaid plan\b",
        r"\bstarts at \$",
        r"\bstarting at \$",
        r"\bper month\b",
        r"\bper user/month\b",
        r"\bmonthly plan\b",
        r"\bannual plan\b",
    ],
}


def classify_pricing(text):

    text = text.lower()

    # Enterprise evidence first
    for pattern in PRICE_PATTERNS["ENTERPRISE"]:
        if re.search(pattern, text):
            return "ENTERPRISE"

    # Freemium before free
    for pattern in PRICE_PATTERNS["FREEMIUM"]:
        if re.search(pattern, text):
            return "FREEMIUM"

    for pattern in PRICE_PATTERNS["PAID"]:
        if re.search(pattern, text):
            return "PAID"

    for pattern in PRICE_PATTERNS["FREE"]:
        if re.search(pattern, text):
            return "FREE"

    return None


def fetch_page(url):

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=20,
            allow_redirects=True,
        )

        if response.status_code != 200:
            return None, response.url, response.status_code

        content_type = response.headers.get(
            "content-type",
            ""
        ).lower()

        if "text/html" not in content_type:
            return None, response.url, response.status_code

        return response.text, response.url, response.status_code

    except Exception:
        return None, url, None


def get_urls(record):

    urls = []

    source_url = (
        record
        .get("source", {})
        .get("url")
    )

    if source_url:
        urls.append(source_url)

    content = record.get(
        "content",
        {}
    )

    for key in [
        "website",
        "url",
        "productUrl",
    ]:

        value = content.get(key)

        if value:
            urls.append(value)

    return list(dict.fromkeys(urls))


def main():

    rows = [
        json.loads(line)
        for line in INPUT.open(
            encoding="utf-8"
        )
        if line.strip()
    ]

    print("TOTAL PRODUCTS:", len(rows))

    pricing_counts = {
        "FREE": 0,
        "FREEMIUM": 0,
        "PAID": 0,
        "ENTERPRISE": 0,
        "UNKNOWN": 0,
    }

    output_rows = []

    session = requests.Session()
    session.headers.update(HEADERS)

    for index, record in enumerate(rows, 1):

        content = record.setdefault(
            "content",
            {}
        )

        # Preserve an already verified value
        current = content.get(
            "pricingModel"
        )

        if current in {
            "FREE",
            "FREEMIUM",
            "PAID",
            "ENTERPRISE",
        }:

            pricing_counts[current] += 1
            output_rows.append(record)
            continue

        pricing = None

        for url in get_urls(record):

            # Product Hunt redirects cannot be used as
            # evidence when they return 403.
            if "producthunt.com/r/" in url:
                continue

            html, final_url, status = fetch_page(
                url
            )

            if not html:
                continue

            # Keep only visible-ish page text.
            from bs4 import BeautifulSoup

            soup = BeautifulSoup(
                html,
                "html.parser"
            )

            for element in soup(
                ["script", "style", "noscript"]
            ):
                element.decompose()

            text = soup.get_text(
                " ",
                strip=True
            )

            pricing = classify_pricing(
                text
            )

            if pricing:
                break

        content["pricingModel"] = pricing

        if pricing:
            pricing_counts[pricing] += 1
        else:
            pricing_counts["UNKNOWN"] += 1

        output_rows.append(record)

        if index % 25 == 0:
            print(
                f"Processed {index}/{len(rows)}"
            )

        # Be polite to external sites.
        time.sleep(0.25)

    # --------------------------------------------------------
    # JSONL
    # --------------------------------------------------------

    with OUTPUT_JSONL.open(
        "w",
        encoding="utf-8"
    ) as f:

        for record in output_rows:

            f.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )

    # --------------------------------------------------------
    # CSV
    # --------------------------------------------------------

    fields = [
        "schemaVersion",
        "recordType",
        "source.name",
        "source.url",
        "content.startupName",
        "content.pricingModel",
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

        for record in output_rows:

            writer.writerow({
                "schemaVersion":
                    record.get(
                        "schemaVersion"
                    ),

                "recordType":
                    record.get(
                        "recordType"
                    ),

                "source.name":
                    record.get(
                        "source",
                        {}
                    ).get(
                        "name"
                    ),

                "source.url":
                    record.get(
                        "source",
                        {}
                    ).get(
                        "url"
                    ),

                "content.startupName":
                    record.get(
                        "content",
                        {}
                    ).get(
                        "startupName"
                    ),

                "content.pricingModel":
                    record.get(
                        "content",
                        {}
                    ).get(
                        "pricingModel"
                    ),

                "collectedAt":
                    record.get(
                        "collectedAt"
                    ),
            })

    print()
    print("=" * 60)
    print("PRODUCT PRICING ENRICHMENT COMPLETE")
    print("=" * 60)

    print("TOTAL:", len(output_rows))

    for key, value in pricing_counts.items():
        print(f"{key}: {value}")

    print()
    print("JSONL:", OUTPUT_JSONL)
    print("CSV:", OUTPUT_CSV)


if __name__ == "__main__":
    main()
