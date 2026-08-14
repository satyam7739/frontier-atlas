from src.ingestion.config import (
    ALL_SOURCES,
    RESEARCH_SOURCES,
)

from src.ingestion.models import (
    SourceType,
)


def main():

    print()
    print(
        "========== INGESTION CONFIG =========="
    )

    print(
        "TOTAL SOURCES:",
        len(ALL_SOURCES),
    )

    print(
        "RESEARCH SOURCES:",
        len(RESEARCH_SOURCES),
    )

    for source in RESEARCH_SOURCES:

        print()
        print(
            "NAME:",
            source.name,
        )

        print(
            "URL:",
            source.url,
        )

        print(
            "TYPE:",
            source.source_type.value,
        )

        print(
            "ENABLED:",
            source.enabled,
        )

    assert (
        len(RESEARCH_SOURCES) == 2
    )

    assert (
        RESEARCH_SOURCES[0].source_type
        == SourceType.RESEARCH
    )

    assert (
        RESEARCH_SOURCES[1].source_type
        == SourceType.RESEARCH
    )

    print()
    print(
        "INGESTION CONFIG TEST: PASS"
    )


if __name__ == "__main__":
    main()