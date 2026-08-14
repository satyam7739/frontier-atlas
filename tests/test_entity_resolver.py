from src.resolver.entity_resolver import (
    build_entity_key,
    normalize_url,
    resolve_records,
)


def test_arxiv_versions_are_same_entity():

    record_a = {
        "recordId": "a",
        "source": {
            "name": "arXiv",
            "url": "https://arxiv.org/abs/2608.07460v1",
        },
        "content": {
            "title": "CreativeInstruct",
        },
    }

    record_b = {
        "recordId": "b",
        "source": {
            "name": "arXiv",
            "url": "https://arxiv.org/abs/2608.07460",
        },
        "content": {
            "title": "CreativeInstruct: Scalably Teaching LLMs",
        },
    }

    result = resolve_records(
        record_a,
        record_b,
    )

    assert result.matched is True
    assert result.confidence == 1.0
    assert result.reason == "EXACT_CANONICAL_ID"

    assert (
        build_entity_key(record_a)
        == build_entity_key(record_b)
    )


def test_tracking_parameters_are_removed():

    url = (
        "https://example.com/paper"
        "?utm_source=test"
        "&utm_campaign=abc"
    )

    assert (
        normalize_url(url)
        == "https://example.com/paper"
    )


def test_identical_titles_match():

    record_a = {
        "recordId": "a",
        "source": {
            "url": "https://example.com/a",
        },
        "content": {
            "title": (
                "CreativeInstruct: "
                "Scalably Teaching LLMs"
            ),
        },
    }

    record_b = {
        "recordId": "b",
        "source": {
            "url": "https://example.com/b",
        },
        "content": {
            "title": (
                "CreativeInstruct: "
                "Scalably Teaching LLMs"
            ),
        },
    }

    result = resolve_records(
        record_a,
        record_b,
    )

    assert result.matched is True
    assert result.confidence >= 0.92


def test_different_titles_do_not_match():

    record_a = {
        "recordId": "a",
        "source": {
            "url": "https://example.com/a",
        },
        "content": {
            "title": "Quantum Computing Advances",
        },
    }

    record_b = {
        "recordId": "b",
        "source": {
            "url": "https://example.com/b",
        },
        "content": {
            "title": "Cooking Recipes for Beginners",
        },
    }

    result = resolve_records(
        record_a,
        record_b,
    )

    assert result.matched is False