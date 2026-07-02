from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Chunk, Document
from app.services.chunker import build_chunks
from app.services.file_loader import load_supported_files


@dataclass(slots=True)
class IndexingResult:
    project_name: str
    indexed_files: list[str]
    total_chunks: int
    skipped_files: list[str]


class ProjectIndexer:
    def __init__(self, chunk_size: int, chunk_overlap: int) -> None:
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def index_project(
        self,
        session: Session,
        project_name: str,
        project_dir: Path,
    ) -> IndexingResult:
        project_files, skipped_files = load_supported_files(project_dir)
        indexed_files: list[str] = []
        total_chunks = 0

        existing_documents = session.scalars(
            select(Document).where(Document.project_name == project_name)
        ).all()

        try:
            for document in existing_documents:
                session.delete(document)

            session.flush()

            for project_file in project_files:
                segments = build_chunks(
                    project_file.content,
                    max_chars=self.chunk_size,
                    overlap_chars=self.chunk_overlap,
                )
                if not segments:
                    skipped_files.append(project_file.relative_path)
                    continue

                document = Document(
                    project_name=project_name,
                    relative_path=project_file.relative_path,
                    extension=project_file.extension,
                    content_hash=sha256(project_file.content.encode("utf-8")).hexdigest(),
                    chunk_count=len(segments),
                )
                document.chunks = [
                    Chunk(
                        chunk_index=segment.chunk_index,
                        start_line=segment.start_line,
                        end_line=segment.end_line,
                        text=segment.text,
                    )
                    for segment in segments
                ]

                session.add(document)
                indexed_files.append(project_file.relative_path)
                total_chunks += len(segments)

            session.commit()
        except Exception:
            session.rollback()
            raise

        return IndexingResult(
            project_name=project_name,
            indexed_files=indexed_files,
            total_chunks=total_chunks,
            skipped_files=skipped_files,
        )

