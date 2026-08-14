import asyncio
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup


INPUT_PATH = Path(
    "data/products_raw.jsonl"
)

OUTPUT_PATH = Path(
    "data/products_enriched.jsonl"
)


def clean_text(
    value: str | None,
) -> str | None:

    if not isinstance(
        value,
        str,
    ):
        return None

    value = re.sub(
        r"\s+",
        " ",
        value,
    ).strip()

    return value or None


def valid_url(
    value: str | None,
) -> bool:

    if not isinstance(
        value,
        str,
    ):
        return False

    try:

        parsed = urlparse(
            value
        )

    except ValueError:

        return False

    return (
        parsed.scheme
        in (
            "http",
            "https",
        )
        and bool(
            parsed.netloc
        )
    )


def extract_actual_url(
    value: str | None,
) -> str | None:

    if not isinstance(
        value,
        str,
    ):
        return None

    value = value.strip()

    # Handles normal URLs.
    if valid_url(value):

        return value

    # Handles markdown-style URLs:
    # [text](https://example.com)
    match = re.search(
        r"\((https?://[^)]+)\)",
        value,
    )

    if match:

        return match.group(1)

    return None


def detect_pricing_model(
    text: str,
) -> str | None:

    text = text.lower()

    # Enterprise pricing
    if (
        "enterprise pricing" in text
        or "enterprise plan" in text
        or "contact sales" in text
    ):

        return "ENTERPRISE"

    has_free = bool(
        re.search(
            r"\bfree\b",
            text,
        )
    )

    has_paid = bool(
        re.search(
            r"[$€£]\s?\d+"
            r"|\b\d+\s?"
            r"(?:usd|eur|gbp)"
            r"\b"
            r"|\bpaid plan\b"
            r"|\bpaid plans\b",
            text,
        )
    )

    if has_free and has_paid:

        return "FREEMIUM"

    if has_paid:

        return "PAID"

    if has_free:

        return "FREE"

    return None


def extract_organization_name(
    soup: BeautifulSoup,
) -> str | None:

    # --------------------------------
    # JSON-LD Organization
    # --------------------------------

    for script in soup.find_all(
        "script",
        type="application/ld+json",
    ):

        try:

            data = json.loads(
                script.string or ""
            )

        except Exception:

            continue

        objects = (
            data
            if isinstance(
                data,
                list,
            )
            else [data]
        )

        for obj in objects:

            if not isinstance(
                obj,
                dict,
            ):
                continue

            obj_type = obj.get(
                "@type"
            )

            if (
                obj_type
                in (
                    "Organization",
                    "Corporation",
                    "LocalBusiness",
                    "SoftwareApplication",
                )
            ):

                name = clean_text(
                    obj.get(
                        "name"
                    )
                )

                if name:

                    return name

    # --------------------------------
    # OpenGraph site name
    # --------------------------------

    meta = soup.find(
        "meta",
        property="og:site_name",
    )

    if meta:

        name = clean_text(
            meta.get(
                "content"
            )
        )

        if name:

            return name

    return None


async def fetch_website(
    client: httpx.AsyncClient,
    url: str,
) -> tuple[str | None, str | None]:

    try:

        response = await client.get(
            url
        )

        response.raise_for_status()

        return (
            str(
                response.url
            ),
            response.text,
        )

    except Exception:

        return (
            None,
            None,
        )


async def main():

    print()
    print(
        "========== PRODUCT TRANSFORMATION =========="
    )

    if not INPUT_PATH.exists():

        raise FileNotFoundError(
            INPUT_PATH
        )

    with INPUT_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:

        raw_records = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    print(
        "RAW PRODUCTS:",
        len(raw_records),
    )

    output = []

    startup_found = 0
    pricing_found = 0
    website_failed = 0
    duplicates = 0

    seen_ids = set()

    async with httpx.AsyncClient(
        timeout=15,
        follow_redirects=True,
        headers={
            "User-Agent": (
                "FrontierAtlas/1.0 "
                "(research project)"
            )
        },
    ) as client:

        for index, raw in enumerate(
            raw_records,
            start=1,
        ):

            product_id = str(
                raw.get(
                    "id"
                )
            )

            if (
                not product_id
                or product_id == "None"
            ):

                continue

            record_id = (
                f"product:producthunt:"
                f"{product_id}"
            )

            if record_id in seen_ids:

                duplicates += 1
                continue

            seen_ids.add(
                record_id
            )

            product_name = clean_text(
                raw.get(
                    "name"
                )
            )

            description = (
                clean_text(
                    raw.get(
                        "description"
                    )
                )
                or clean_text(
                    raw.get(
                        "tagline"
                    )
                )
            )

            product_url = (
                extract_actual_url(
                    raw.get(
                        "url"
                    )
                )
            )

            website_url = (
                extract_actual_url(
                    raw.get(
                        "website"
                    )
                )
            )

            startup_name = None
            pricing_model = None
            final_website = website_url

            # --------------------------------
            # Visit Product Hunt website link
            # and resolve to the actual website.
            # --------------------------------

            if website_url:

                final_url, html = (
                    await fetch_website(
                        client,
                        website_url,
                    )
                )

                if html:

                    final_website = (
                        final_url
                        or website_url
                    )

                    soup = BeautifulSoup(
                        html,
                        "html.parser",
                    )

                    startup_name = (
                        extract_organization_name(
                            soup
                        )
                    )

                    page_text = clean_text(
                        soup.get_text(
                            " ",
                            strip=True,
                        )
                    ) or ""

                    pricing_model = (
                        detect_pricing_model(
                            page_text
                        )
                    )

                else:

                    website_failed += 1

            # --------------------------------
            # Counters
            # --------------------------------

            if startup_name:

                startup_found += 1

            if pricing_model:

                pricing_found += 1

            # --------------------------------
            # Final PDF-style record
            # --------------------------------

            record = {
                "recordId": record_id,

                "schemaVersion": "1.0",

                "recordType": "PRODUCT",

                "source": {
                    "name": "Product Hunt",
                    "url": (
                        product_url
                        or (
                            "https://www.producthunt.com/"
                            f"products/{raw.get('slug', '')}"
                        )
                    ),
                },

                "content": {
                    "productName": (
                        product_name
                    ),

                    "startupName": (
                        startup_name
                    ),

                    "description": (
                        description
                    ),

                    "pricingModel": (
                        pricing_model
                    ),

                    "website": (
                        final_website
                    ),

                    "productHuntUrl": (
                        product_url
                    ),

                    "makers": (
                        raw.get(
                            "makers",
                            []
                        )
                    ),
                },

                "processing": {
                    "status": "VALIDATED",
                },

                "collectedAt": (
                    datetime.now(
                        timezone.utc
                    ).isoformat()
                ),
            }

            output.append(
                record
            )

            if (
                index % 50 == 0
                or index == len(
                    raw_records
                )
            ):

                print(
                    "PROCESSED:",
                    index,
                    "/",
                    len(raw_records),
                    "| STARTUPS:",
                    startup_found,
                    "| PRICING:",
                    pricing_found,
                )

            await asyncio.sleep(
                0.05
            )

    # --------------------------------
    # Write
    # --------------------------------

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:

        for record in output:

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                )
                + "\n"
            )

    print()
    print(
        "========== PRODUCT TRANSFORMATION SUMMARY =========="
    )

    print(
        "RAW:",
        len(raw_records),
    )

    print(
        "OUTPUT:",
        len(output),
    )

    print(
        "STARTUP NAMES FOUND:",
        startup_found,
    )

    print(
        "PRICING MODELS FOUND:",
        pricing_found,
    )

    print(
        "WEBSITE FETCH FAILED:",
        website_failed,
    )

    print(
        "DUPLICATES:",
        duplicates,
    )

    print(
        "OUTPUT:",
        OUTPUT_PATH,
    )

    print()
    print(
        "PRODUCT TRANSFORMATION COMPLETE"
    )


if __name__ == "__main__":
    asyncio.run(main())