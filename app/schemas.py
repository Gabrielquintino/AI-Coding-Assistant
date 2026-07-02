from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class IndexRequest(BaseModel):
    project_path: str = Field(
        default="sample_project",
        min_length=1,
        description="Path relative to the examples directory.",
    )

    @field_validator("project_path")
    @classmethod
    def normalize_project_path(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("project_path cannot be empty.")
        return normalized


class IndexResponse(BaseModel):
    project_name: str
    indexed_files: list[str]
    total_chunks: int
    skipped_files: list[str]


class AskRequest(BaseModel):
    question: str = Field(min_length=3)
    project_name: str = Field(default="sample_project", min_length=1)
    top_k: int = Field(default=4, ge=1, le=10)

    @field_validator("question")
    @classmethod
    def normalize_question(cls, value: str) -> str:
        normalized = value.strip()
        if len(normalized) < 3:
            raise ValueError("question must have at least 3 characters.")
        return normalized

    @field_validator("project_name")
    @classmethod
    def normalize_project_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("project_name cannot be empty.")
        return normalized


class ReferenceChunk(BaseModel):
    file_path: str
    chunk_index: int
    start_line: int
    end_line: int
    score: float
    text: str


class AskResponse(BaseModel):
    project_name: str
    mode: Literal["simulated", "openai"]
    answer: str
    references: list[ReferenceChunk]
    warning: str | None = None
