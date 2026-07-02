from __future__ import annotations

from dataclasses import dataclass
from textwrap import shorten

from app.config import Settings
from app.services.retrieval import ScoredChunk


@dataclass(slots=True)
class AnswerPayload:
    answer: str
    mode: str
    warning: str | None = None


class AnswerService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def answer_question(
        self,
        question: str,
        project_name: str,
        references: list[ScoredChunk],
    ) -> AnswerPayload:
        if not references:
            return AnswerPayload(
                answer="No indexed chunks were found for this project. Run /index before asking questions.",
                mode="simulated",
            )

        if self.settings.openai_api_key:
            try:
                answer = self._generate_openai_answer(question, project_name, references)
                return AnswerPayload(answer=answer, mode="openai")
            except Exception as exc:
                return AnswerPayload(
                    answer=self._generate_simulated_answer(question, references),
                    mode="simulated",
                    warning=f"OpenAI request failed, using local fallback: {exc.__class__.__name__}",
                )

        return AnswerPayload(
            answer=self._generate_simulated_answer(question, references),
            mode="simulated",
        )

    def _generate_openai_answer(
        self,
        question: str,
        project_name: str,
        references: list[ScoredChunk],
    ) -> str:
        from openai import OpenAI

        client = OpenAI(api_key=self.settings.openai_api_key)
        response = client.responses.create(
            model=self.settings.openai_model,
            instructions=(
                "You answer questions about source code. Use only the provided context. "
                "If the context is not enough, say so clearly."
            ),
            input=self._build_prompt(question, project_name, references),
        )
        return response.output_text.strip()

    def _generate_simulated_answer(
        self,
        question: str,
        references: list[ScoredChunk],
    ) -> str:
        file_list = ", ".join(sorted({reference.file_path for reference in references}))
        highlights = []

        for reference in references[:2]:
            excerpt = shorten(" ".join(reference.text.split()), width=180, placeholder="...")
            highlights.append(
                f"{reference.file_path} (lines {reference.start_line}-{reference.end_line}) shows: {excerpt}"
            )

        details = " ".join(highlights)
        return (
            f"Simulated answer for: {question}. "
            f"The most relevant files are {file_list}. "
            f"{details}"
        )

    def _build_prompt(
        self,
        question: str,
        project_name: str,
        references: list[ScoredChunk],
    ) -> str:
        context_blocks = []

        for reference in references:
            context_blocks.append(
                "\n".join(
                    [
                        f"File: {reference.file_path}",
                        f"Lines: {reference.start_line}-{reference.end_line}",
                        f"Score: {reference.score}",
                        reference.text,
                    ]
                )
            )

        context = "\n\n".join(context_blocks)
        return (
            f"Project: {project_name}\n"
            f"Question: {question}\n\n"
            f"Context:\n{context}"
        )

