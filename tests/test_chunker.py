from src.llm.chunker import (
    chunk_text,
)


def main():

    content = (
        "A" * 25000
    )

    chunks = chunk_text(
        content,
        max_chars=10000,
    )

    print()
    print(
        "========== CHUNKER =========="
    )

    print(
        "TOTAL CHUNKS:",
        len(chunks),
    )

    for chunk in chunks:

        print(
            "CHUNK:",
            chunk.index,
            "/",
            chunk.total,
            "SIZE:",
            len(chunk.text),
        )

    assert len(chunks) == 3

    assert all(
        len(chunk.text) <= 10000
        for chunk in chunks
    )

    assert (
        chunks[0].total
        == 3
    )

    print()
    print(
        "CHUNKER TEST: PASS"
    )


if __name__ == "__main__":
    main()