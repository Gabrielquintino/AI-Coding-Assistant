from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.database import create_engine_and_session, get_session_dependency, init_database
from app.schemas import AskRequest, AskResponse, IndexRequest, IndexResponse, ReferenceChunk
from app.services.answering import AnswerService
from app.services.file_loader import resolve_project_directory
from app.services.indexer import ProjectIndexer
from app.services.retrieval import ChunkRetriever


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    engine, session_factory = create_engine_and_session(settings.database_url)
    get_session = get_session_dependency(session_factory)

    indexer = ProjectIndexer(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    retriever = ChunkRetriever()
    answer_service = AnswerService(settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        init_database(engine)
        app.state.settings = settings
        yield
        engine.dispose()

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="API that indexes local code files and answers questions about the project.",
        lifespan=lifespan,
    )

    @app.get("/")
    def read_root() -> dict[str, str]:
        return {
            "name": settings.app_name,
            "status": "ok",
            "docs": "/docs",
        }

    @app.post("/index", response_model=IndexResponse)
    def index_project(
        payload: IndexRequest,
        session: Session = Depends(get_session),
    ) -> IndexResponse:
        try:
            project_dir, project_name = resolve_project_directory(
                settings.examples_dir,
                payload.project_path,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        result = indexer.index_project(session, project_name, project_dir)
        return IndexResponse(
            project_name=result.project_name,
            indexed_files=result.indexed_files,
            total_chunks=result.total_chunks,
            skipped_files=result.skipped_files,
        )

    @app.post("/ask", response_model=AskResponse)
    def ask_question(
        payload: AskRequest,
        session: Session = Depends(get_session),
    ) -> AskResponse:
        references = retriever.find_relevant_chunks(
            session=session,
            project_name=payload.project_name,
            question=payload.question,
            top_k=payload.top_k,
        )
        if not references:
            raise HTTPException(
                status_code=404,
                detail="No indexed content found for this project. Call /index first.",
            )

        answer = answer_service.answer_question(
            question=payload.question,
            project_name=payload.project_name,
            references=references,
        )

        return AskResponse(
            project_name=payload.project_name,
            mode=answer.mode,
            answer=answer.answer,
            warning=answer.warning,
            references=[
                ReferenceChunk(
                    file_path=reference.file_path,
                    chunk_index=reference.chunk_index,
                    start_line=reference.start_line,
                    end_line=reference.end_line,
                    score=reference.score,
                    text=reference.text,
                )
                for reference in references
            ],
        )

    return app


app = create_app()

