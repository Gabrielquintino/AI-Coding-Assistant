from pathlib import Path
from typing import Iterable

BASE_DIR = Path(__file__).resolve().parent


def load_tasks(source_file: str) -> list[str]:
    raw_text = (BASE_DIR / source_file).read_text(encoding="utf-8")
    return [line.strip() for line in raw_text.splitlines() if line.strip()]


def build_repository_summary(repository_name: str, tasks: Iterable[str]) -> str:
    items = "\n".join(f"- {task}" for task in tasks)
    return f"Repository: {repository_name}\nPending tasks:\n{items}"


def preview_repository(repository_name: str, source_file: str = "tasks.txt") -> str:
    tasks = load_tasks(source_file)
    return build_repository_summary(repository_name, tasks)


if __name__ == "__main__":
    print(preview_repository("sample-project"))
