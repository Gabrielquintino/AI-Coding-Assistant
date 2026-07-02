from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

SUPPORTED_EXTENSIONS = {".py", ".js", ".ts", ".md", ".txt"}


@dataclass(slots=True)
class ProjectFile:
    absolute_path: Path
    relative_path: str
    extension: str
    content: str


def resolve_project_directory(examples_dir: Path, project_path: str) -> tuple[Path, str]:
    raw_path = Path(project_path.strip())
    if raw_path.is_absolute():
        raise ValueError("Use a path relative to the examples directory.")

    if raw_path.parts and raw_path.parts[0] == "examples":
        raw_path = Path(*raw_path.parts[1:])

    root_dir = examples_dir.resolve()
    candidate = (root_dir / raw_path).resolve()

    if candidate != root_dir and root_dir not in candidate.parents:
        raise ValueError("The requested path must stay inside examples/.")

    if not candidate.exists() or not candidate.is_dir():
        raise FileNotFoundError(f"Project directory not found: {project_path}")

    relative_name = candidate.relative_to(root_dir).as_posix()
    project_name = relative_name or candidate.name
    return candidate, project_name


def load_supported_files(project_dir: Path) -> tuple[list[ProjectFile], list[str]]:
    project_dir = project_dir.resolve()
    files: list[ProjectFile] = []
    skipped_files: list[str] = []

    for path in sorted(project_dir.rglob("*")):
        if not path.is_file():
            continue

        relative_path = path.relative_to(project_dir).as_posix()
        extension = path.suffix.lower()
        if extension not in SUPPORTED_EXTENSIONS:
            skipped_files.append(relative_path)
            continue

        content = path.read_text(encoding="utf-8", errors="ignore")
        files.append(
            ProjectFile(
                absolute_path=path,
                relative_path=relative_path,
                extension=extension,
                content=content,
            )
        )

    return files, skipped_files

