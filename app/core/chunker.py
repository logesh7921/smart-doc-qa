from dataclasses import dataclass

from app.config import settings


@dataclass
class Chunk:
    text: str
    index: int
    source_file: str
    start_char: int
    end_char: int


def chunk_text(
    text: str,
    source_file: str,
    chunk_size: int = None,
    chunk_overlap: int = None,
) -> list[Chunk]:
    """
    Split text into overlapping chunks using sentence-aware boundaries.

    Instead of splitting mid-sentence, this chunker tries to break at
    sentence endings (periods, newlines) to preserve meaning.
    """
    chunk_size = chunk_size or settings.CHUNK_SIZE
    chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP

    if not text or not text.strip():
        return []

    # Split into sentences first
    sentences = _split_into_sentences(text)

    chunks = []
    current_chunk_sentences = []
    current_length = 0
    chunk_start = 0
    char_position = 0

    for sentence in sentences:
        sentence_length = len(sentence)

        # If adding this sentence exceeds chunk_size, finalize current chunk
        if current_length + sentence_length > chunk_size and current_chunk_sentences:
            chunk_text_str = " ".join(current_chunk_sentences)
            chunks.append(
                Chunk(
                    text=chunk_text_str.strip(),
                    index=len(chunks),
                    source_file=source_file,
                    start_char=chunk_start,
                    end_char=chunk_start + len(chunk_text_str),
                )
            )

            # Calculate overlap: keep last few sentences that fit in overlap size
            overlap_sentences = []
            overlap_length = 0
            for s in reversed(current_chunk_sentences):
                if overlap_length + len(s) <= chunk_overlap:
                    overlap_sentences.insert(0, s)
                    overlap_length += len(s) + 1
                else:
                    break

            current_chunk_sentences = overlap_sentences
            current_length = overlap_length
            chunk_start = char_position - overlap_length

        current_chunk_sentences.append(sentence)
        current_length += sentence_length + 1
        char_position += sentence_length + 1

    # Don't forget the last chunk
    if current_chunk_sentences:
        chunk_text_str = " ".join(current_chunk_sentences)
        chunks.append(
            Chunk(
                text=chunk_text_str.strip(),
                index=len(chunks),
                source_file=source_file,
                start_char=chunk_start,
                end_char=chunk_start + len(chunk_text_str),
            )
        )

    return chunks


def _split_into_sentences(text: str) -> list[str]:
    """Split text into sentences using basic heuristics."""
    import re

    # Split on sentence-ending punctuation followed by whitespace
    raw_sentences = re.split(r"(?<=[.!?])\s+|\n\n+", text)

    # Filter out empty strings and strip whitespace
    sentences = [s.strip() for s in raw_sentences if s.strip()]
    return sentences
