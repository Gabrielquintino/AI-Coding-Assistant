from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class ChunkSegment:
    chunk_index: int
    start_line: int
    end_line: int
    text: str


def build_chunks(text: str, max_chars: int, overlap_chars: int) -> list[ChunkSegment]:
    if not text.strip():
        return []

    lines = text.splitlines(keepends=True)
    if not lines:
        return []

    chunks: list[ChunkSegment] = []
    start = 0
    chunk_index = 0

    while start < len(lines):
        current_chars = 0
        end = start

        while end < len(lines):
            next_line = lines[end]
            if current_chars + len(next_line) > max_chars and end > start:
                break
            current_chars += len(next_line)
            end += 1

        chunk_text = "".join(lines[start:end]).strip()
        if chunk_text:
            chunks.append(
                ChunkSegment(
                    chunk_index=chunk_index,
                    start_line=start + 1,
                    end_line=end,
                    text=chunk_text,
                )
            )
            chunk_index += 1

        if end >= len(lines):
            break

        next_start = end
        if overlap_chars > 0:
            overlap_start = end
            overlap_size = 0

            while overlap_start > start and overlap_size < overlap_chars:
                overlap_start -= 1
                overlap_size += len(lines[overlap_start])

            if overlap_start < end:
                next_start = overlap_start

        if next_start <= start:
            next_start = end

        start = next_start

    return chunks

