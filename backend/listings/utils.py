"""Utility functions for the Vantae Homes listings app."""


def chunk_text(text, chunk_size=700, overlap=120):
    """
    Split text into chunks respecting paragraph/sentence boundaries.

    Args:
        text (str): The full text to split.
        chunk_size (int): Approximate maximum characters per chunk.
        overlap (int): Number of characters to overlap between consecutive chunks.

    Yields:
        str: Each text chunk.
    """
    if not text:
        return

    # Normalize whitespace
    text = " ".join(text.split())

    paragraphs = text.split("\n\n")

    current_chunk = []
    current_length = 0
    chunk_index = 0

    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue

        # If a single paragraph exceeds chunk_size, split on sentences
        if len(paragraph) > chunk_size:
            # Sentence split fallback
            sentences = []
            # Simple sentence splitter on period followed by space or end-of-string
            remaining = paragraph
            while remaining:
                # Find the next sentence boundary (period, question mark, exclamation)
                idx = max(
                    remaining.find(". "), remaining.find("? "), remaining.find("! ")
                )
                if idx == -1:
                    # No sentence boundary found; treat the rest as one sentence
                    sentences.append(remaining.strip())
                    remaining = ""
                else:
                    sentences.append(remaining[: idx + 1].strip())
                    remaining = remaining[idx + 2:].strip()

            for sentence in sentences:
                s_len = len(sentence)
                if current_length + s_len > chunk_size and current_chunk:
                    # Yield current chunk with overlap
                    overlap_text = " ".join(current_chunk[-overlap // 50 :]) if current_length > overlap else ""
                    combined = " ".join(current_chunk) + " " + sentence
                    # Trim to chunk_size with overlap
                    if len(combined) > chunk_size:
                        combined = combined[:chunk_size]
                    yield combined
                    # Reset current chunk with overlap tail
                    current_chunk = []
                    current_length = 0
                    # Add last part of previous chunk as overlap
                    if overlap_text:
                        current_chunk.append(overlap_text)
                        current_length = len(overlap_text)
                current_chunk.append(sentence)
                current_length += s_len
        else:
            # Paragraph fits within chunk_size; accumulate
            if current_length + len(paragraph) > chunk_size and current_chunk:
                # Yield current chunk
                yield " ".join(current_chunk)
                # Start new chunk with overlap
                overlap_start = max(0, len(current_chunk) - max(1, overlap // 50))
                current_chunk = current_chunk[overlap_start:]
                current_length = sum(len(p) for p in current_chunk)
            current_chunk.append(paragraph)
            current_length += len(paragraph)

    # Yield remaining chunk
    if current_chunk:
        yield " ".join(current_chunk)