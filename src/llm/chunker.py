from __future__ import annotations

import re
from dataclasses import dataclass


# ============================================================
# CONFIGURATION
# ============================================================

DEFAULT_MAX_CHARS = 12000

# Keep a small overlap so information near a boundary
# is not completely lost between chunks.
DEFAULT_OVERLAP_CHARS = 500


# ============================================================
# DATA MODEL
# ============================================================

@dataclass
class TextChunk:
    index: int
    text: str
    start_char: int
    end_char: int


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_whitespace(
    text: str,
) -> str:

    if not isinstance(
        text,
        str,
    ):
        return ""

    text = text.replace(
        "\r\n",
        "\n",
    )

    text = text.replace(
        "\r",
        "\n",
    )

    # Keep paragraph boundaries.
    text = re.sub(
        r"[ \t]+",
        " ",
        text,
    )

    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text,
    )

    return text.strip()


# ============================================================
# SENTENCE SPLITTING
# ============================================================

def split_sentences(
    text: str,
) -> list[str]:

    if not text.strip():
        return []

    # Split after sentence-ending punctuation when followed
    # by whitespace.
    #
    # This intentionally remains lightweight and dependency-free.
    parts = re.split(
        r"(?<=[.!?])\s+",
        text.strip(),
    )

    return [
        part.strip()
        for part in parts
        if part.strip()
    ]


# ============================================================
# HARD SPLIT
# ============================================================

def hard_split(
    text: str,
    max_chars: int,
) -> list[str]:

    chunks = []

    start = 0
    length = len(text)

    while start < length:

        end = min(
            start + max_chars,
            length,
        )

        chunks.append(
            text[start:end].strip()
        )

        start = end

    return [
        chunk
        for chunk in chunks
        if chunk
    ]


# ============================================================
# PARAGRAPH-AWARE SPLIT
# ============================================================

def build_units(
    text: str,
    max_chars: int,
) -> list[str]:

    paragraphs = re.split(
        r"\n\s*\n",
        text,
    )

    units = []

    for paragraph in paragraphs:

        paragraph = paragraph.strip()

        if not paragraph:
            continue

        # A paragraph that fits is the best unit.
        if len(paragraph) <= max_chars:

            units.append(
                paragraph
            )

            continue

        # Large paragraph:
        # preserve sentence boundaries where possible.
        sentences = split_sentences(
            paragraph
        )

        if not sentences:

            units.extend(
                hard_split(
                    paragraph,
                    max_chars,
                )
            )

            continue

        current = ""

        for sentence in sentences:

            if not current:

                if len(sentence) <= max_chars:

                    current = sentence

                else:

                    units.extend(
                        hard_split(
                            sentence,
                            max_chars,
                        )
                    )

                continue

            candidate = (
                current
                + " "
                + sentence
            )

            if len(candidate) <= max_chars:

                current = candidate

            else:

                units.append(
                    current
                )

                if len(sentence) <= max_chars:

                    current = sentence

                else:

                    units.extend(
                        hard_split(
                            sentence,
                            max_chars,
                        )
                    )

                    current = ""

        if current:

            units.append(
                current
            )

    return units


# ============================================================
# MAIN CHUNKER
# ============================================================

def chunk_text(
    text: str,
    max_chars: int = DEFAULT_MAX_CHARS,
    overlap_chars: int = DEFAULT_OVERLAP_CHARS,
) -> list[TextChunk]:

    if not isinstance(
        text,
        str,
    ):

        return []

    text = normalize_whitespace(
        text
    )

    if not text:
        return []

    if max_chars <= 0:

        raise ValueError(
            "max_chars must be greater than 0"
        )

    if overlap_chars < 0:

        raise ValueError(
            "overlap_chars cannot be negative"
        )

    if overlap_chars >= max_chars:

        raise ValueError(
            "overlap_chars must be smaller "
            "than max_chars"
        )

    # --------------------------------------------------------
    # Small content
    # --------------------------------------------------------

    if len(text) <= max_chars:

        return [
            TextChunk(
                index=0,
                text=text,
                start_char=0,
                end_char=len(text),
            )
        ]

    # --------------------------------------------------------
    # Build semantic-ish units
    # --------------------------------------------------------

    units = build_units(
        text,
        max_chars,
    )

    if not units:

        return []

    # --------------------------------------------------------
    # Pack units into chunks
    # --------------------------------------------------------

    raw_chunks = []

    current = ""

    for unit in units:

        if not current:

            current = unit

            continue

        candidate = (
            current
            + "\n\n"
            + unit
        )

        if len(candidate) <= max_chars:

            current = candidate

        else:

            raw_chunks.append(
                current
            )

            current = unit

    if current:

        raw_chunks.append(
            current
        )

    # --------------------------------------------------------
    # Add controlled overlap
    # --------------------------------------------------------

    final_chunks = []

    search_position = 0

    for index, chunk in enumerate(
        raw_chunks
    ):

        chunk = chunk.strip()

        if not chunk:
            continue

        # Locate this chunk in the original normalized text.
        start = text.find(
            chunk,
            search_position,
        )

        if start < 0:

            start = search_position

        end = start + len(chunk)

        final_text = chunk

        # Add overlap from the previous chunk.
        if (
            index > 0
            and overlap_chars > 0
        ):

            overlap_start = max(
                0,
                start - overlap_chars,
            )

            overlap = text[
                overlap_start:start
            ].strip()

            if overlap:

                final_text = (
                    overlap
                    + "\n\n"
                    + chunk
                )

                start = overlap_start

        final_chunks.append(
            TextChunk(
                index=len(final_chunks),
                text=final_text,
                start_char=start,
                end_char=end,
            )
        )

        search_position = end

    return final_chunks