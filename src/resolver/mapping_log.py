from __future__ import annotations

import json
from pathlib import Path

from src.resolver.entity_resolver import (
    build_entity_key,
    normalize_text,
)


ROOT = Path(__file__).resolve().parents[2]

INPUT_FILES = [
    ROOT / "data" / "startups_final.jsonl",
    ROOT / "data" / "products_final.jsonl",
    ROOT / "data" / "research_papers_final.jsonl",
]

OUTPUT_FILE = ROOT / "data" / "entity_mapping_log.jsonl"


def load_records(path: Path) -> list[dict]:
    records = []

    if not path.exists():
        return records

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:

        for line in file:

            line = line.strip()

            if not line:
                continue

            records.append(
                json.loads(line)
            )

    return records


def get_raw_name(record: dict) -> str:
    content = record.get(
        "content",
        {},
    )

    if not isinstance(content, dict):
        content = {}

    name = (
        content.get("entityName")
        or content.get("name")
        or content.get("title")
        or ""
    )

    return str(name).strip()


def create_mapping(record: dict) -> dict | None:
    raw_name = get_raw_name(record)

    if not raw_name:
        return None

    entity_key = build_entity_key(record)

    if entity_key == "unknown":
        return {
            "raw_name": raw_name,
            "canonical_name": raw_name,
            "method": "NO_USABLE_IDENTITY",
            "confidence": 0.0,
        }

    normalized = normalize_text(raw_name)

    if normalized == raw_name.lower().strip():
        method = "DETERMINISTIC_CANONICALIZATION"
        confidence = 1.0
    else:
        method = "DETERMINISTIC_NORMALIZATION"
        confidence = 1.0

    return {
        "raw_name": raw_name,
        "canonical_name": normalized or raw_name,
        "method": method,
        "confidence": confidence,
    }


def generate_mapping_log() -> int:
    mappings = []

    for input_file in INPUT_FILES:

        for record in load_records(
            input_file
        ):

            mapping = create_mapping(
                record
            )

            if mapping is not None:
                mappings.append(mapping)

    # Deterministic ordering.
    mappings.sort(
        key=lambda item: (
            item["canonical_name"],
            item["raw_name"],
            item["method"],
        )
    )

    # Remove exact duplicate mapping records.
    unique = []
    seen = set()

    for mapping in mappings:

        key = (
            mapping["raw_name"],
            mapping["canonical_name"],
            mapping["method"],
            mapping["confidence"],
        )

        if key in seen:
            continue

        seen.add(key)
        unique.append(mapping)

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8",
    ) as file:

        for mapping in unique:

            file.write(
                json.dumps(
                    mapping,
                    ensure_ascii=False,
                    sort_keys=True,
                )
                + "\n"
            )

    return len(unique)


if __name__ == "__main__":
    count = generate_mapping_log()

    print(
        f"Created {count} entity mappings"
    )

    print(
        f"Output: {OUTPUT_FILE}"
    )