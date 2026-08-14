import json
from pathlib import Path


INPUT = Path("data/startups.jsonl")
OUTPUT = Path("data/startups_final.jsonl")


def transform(record):
    content = record.get("content", {})

    return {
        "schemaVersion": "1.0",
        "recordType": "STARTUP",
        "source": {
            "name": record.get("source", {}).get(
                "name",
                "Y Combinator"
            ),
            "url": content.get(
                "yc_company_url"
            ) or record.get("source", {}).get("url")
        },
        "content": {
            "entityName": content.get("name"),
            "data": {
                "employeeCount": content.get(
                    "employeeCount"
                )
            }
        },
        "collectedAt": record.get("collectedAt")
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

    print(
        f"Created {count} startup records"
    )

    print(
        f"Output: {OUTPUT}"
    )


if __name__ == "__main__":
    main()