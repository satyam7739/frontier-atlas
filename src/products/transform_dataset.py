import json
from pathlib import Path


INPUT = Path("data/products_raw.jsonl")
OUTPUT = Path("data/products_final.jsonl")


def transform(record):
    return {
        "schemaVersion": "1.0",
        "recordType": "PRODUCT",

        "source": {
            "name": "Product Hunt",
            "url": record.get("url")
        },

        "content": {
            "startupName": record.get("name"),
            "pricingModel": None
        },

        "collectedAt": record.get("createdAt")
    }


def main():

    count = 0

    with INPUT.open(
        "r",
        encoding="utf-8"
    ) as source, OUTPUT.open(
        "w",
        encoding="utf-8"
    ) as destination:

        for line in source:

            if not line.strip():
                continue

            record = json.loads(line)

            transformed = transform(record)

            destination.write(
                json.dumps(
                    transformed,
                    ensure_ascii=False
                ) + "\n"
            )

            count += 1

    print(f"Created {count} product records")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    main()