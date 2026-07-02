from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.config import BASE_DIR, Settings
from app.main import create_app


def build_client(tmp_path: Path) -> TestClient:
    database_path = (tmp_path / "test.db").resolve()
    settings = Settings(
        database_url=f"sqlite:///{database_path.as_posix()}",
        examples_dir=(BASE_DIR / "examples").resolve(),
        openai_api_key=None,
    )
    return TestClient(create_app(settings))


def test_index_endpoint_indexes_supported_files(tmp_path: Path) -> None:
    with build_client(tmp_path) as client:
        response = client.post("/index", json={"project_path": "sample_project"})

    assert response.status_code == 200
    payload = response.json()

    assert payload["project_name"] == "sample_project"
    assert set(payload["indexed_files"]) == {
        "README.md",
        "main.py",
        "notes.txt",
        "summary.ts",
        "tasks.txt",
        "utils.js",
    }
    assert payload["total_chunks"] >= len(payload["indexed_files"])
    assert payload["skipped_files"] == []


def test_ask_endpoint_returns_references_after_indexing(tmp_path: Path) -> None:
    with build_client(tmp_path) as client:
        index_response = client.post("/index", json={"project_path": "sample_project"})
        ask_response = client.post(
            "/ask",
            json={
                "project_name": "sample_project",
                "question": "How is the repository summary generated?",
                "top_k": 3,
            },
        )

    assert index_response.status_code == 200
    assert ask_response.status_code == 200

    payload = ask_response.json()
    assert payload["mode"] == "simulated"
    assert payload["references"]
    assert any(reference["file_path"] == "main.py" for reference in payload["references"])
    assert "repository summary" in payload["answer"].lower()


def test_index_rejects_paths_outside_examples(tmp_path: Path) -> None:
    with build_client(tmp_path) as client:
        response = client.post("/index", json={"project_path": "../outside"})

    assert response.status_code == 400
    assert "examples" in response.json()["detail"].lower()

