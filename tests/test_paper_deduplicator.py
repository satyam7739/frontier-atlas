from types import SimpleNamespace

from src.research.paper_deduplicator import (
    deduplicate_papers,
    normalize_paper_url,
)


def test_arxiv_versions_normalize_to_same_url():

    assert (
        normalize_paper_url(
            "https://arxiv.org/abs/2608.07460v1"
        )
        ==
        "https://arxiv.org/abs/2608.07460"
    )

    assert (
        normalize_paper_url(
            "https://arxiv.org/abs/2608.07460v2"
        )
        ==
        "https://arxiv.org/abs/2608.07460"
    )


def test_http_and_https_are_same():

    assert (
        normalize_paper_url(
            "http://arxiv.org/abs/2608.07460"
        )
        ==
        normalize_paper_url(
            "https://arxiv.org/abs/2608.07460"
        )
    )


def test_trailing_slash_is_removed():

    assert (
        normalize_paper_url(
            "https://example.com/paper/"
        )
        ==
        "https://example.com/paper"
    )


def test_duplicate_arxiv_versions_are_removed():

    paper_a = SimpleNamespace(
        paper_url=(
            "https://arxiv.org/abs/2608.07460v1"
        )
    )

    paper_b = SimpleNamespace(
        paper_url=(
            "https://arxiv.org/abs/2608.07460v2"
        )
    )

    paper_c = SimpleNamespace(
        paper_url=(
            "https://arxiv.org/abs/2608.07460"
        )
    )

    result = deduplicate_papers(
        [
            paper_a,
            paper_b,
            paper_c,
        ]
    )

    assert len(result) == 1