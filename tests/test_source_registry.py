from src.ingestion.source_registry import (
    get_real_news_sources,
    get_real_job_sources,
)


def main():

    news = get_real_news_sources()
    jobs = get_real_job_sources()

    print()
    print(
        "========== REAL SOURCES =========="
    )

    print(
        "NEWS SOURCES:",
        len(news),
    )

    for source in news:
        print(
            source.name,
            "->",
            source.url,
        )

    print()
    print(
        "JOB SOURCES:",
        len(jobs),
    )

    for source in jobs:
        print(
            source.name,
            "->",
            source.url,
        )

    assert len(news) == 5
    assert len(jobs) == 5

    assert len({
        source.url
        for source in news
    }) == 5

    assert len({
        source.url
        for source in jobs
    }) == 5

    print()
    print(
        "SOURCE REGISTRY TEST: PASS"
    )


if __name__ == "__main__":
    main()