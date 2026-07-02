from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Chunk, Document

TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_]{2,}")


@dataclass(slots=True)
class ScoredChunk:
    file_path: str
    chunk_index: int
    start_line: int
    end_line: int
    text: str
    score: float


class ChunkRetriever:
    def find_relevant_chunks(
        self,
        session: Session,
        project_name: str,
        question: str,
        top_k: int,
    ) -> list[ScoredChunk]:
        chunks = session.scalars(
            select(Chunk)
            .join(Chunk.document)
            .options(selectinload(Chunk.document))
            .where(Document.project_name == project_name)
        ).all()

        if not chunks:
            return []

        question_terms = Counter(self._tokenize(question))
        scored_chunks: list[ScoredChunk] = []

        for chunk in chunks:
            score = self._score_chunk(
                question_terms=question_terms,
                chunk_text=chunk.text,
                relative_path=chunk.document.relative_path,
            )
            if score <= 0:
                continue

            scored_chunks.append(
                ScoredChunk(
                    file_path=chunk.document.relative_path,
                    chunk_index=chunk.chunk_index,
                    start_line=chunk.start_line,
                    end_line=chunk.end_line,
                    text=chunk.text,
                    score=score,
                )
            )

        if not scored_chunks:
            fallback_chunks = chunks[:top_k]
            return [
                ScoredChunk(
                    file_path=chunk.document.relative_path,
                    chunk_index=chunk.chunk_index,
                    start_line=chunk.start_line,
                    end_line=chunk.end_line,
                    text=chunk.text,
                    score=0.1,
                )
                for chunk in fallback_chunks
            ]

        scored_chunks.sort(key=lambda item: item.score, reverse=True)
        return scored_chunks[:top_k]

    def _score_chunk(
        self,
        question_terms: Counter[str],
        chunk_text: str,
        relative_path: str,
    ) -> float:
        if not question_terms:
            return 0.0

        chunk_terms = Counter(self._tokenize(chunk_text))
        overlap_score = sum(
            min(count, chunk_terms.get(term, 0))
            for term, count in question_terms.items()
        )
        path_bonus = sum(1 for term in question_terms if term in relative_path.lower())
        exact_text_bonus = sum(1 for term in question_terms if term in chunk_text.lower())
        return float(overlap_score + path_bonus + exact_text_bonus)

    def _tokenize(self, text: str) -> list[str]:
        return [token.lower() for token in TOKEN_PATTERN.findall(text)]

