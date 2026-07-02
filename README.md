# ai-coding-assistant-demo

[Leia em portugues (Brasil)](README.pt-BR.md)

A small FastAPI application that indexes files from a local project, stores chunks in
SQLite, and answers questions about the codebase using either a simulated response or
OpenAI when `OPENAI_API_KEY` is available.

## What this project does

- Indexes files from a folder inside `examples/`
- Supports `.py`, `.js`, `.ts`, `.md`, and `.txt` files
- Splits file contents into chunks with line metadata
- Stores documents and chunks in SQLite
- Exposes `POST /index` to index a project
- Exposes `POST /ask` to answer questions about indexed code
- Returns the files and chunks used as references

## Use case

This project is useful when you need to understand a codebase quickly. Instead of
opening many files manually, you index a local project and ask questions like
"where is the repository summary built?" or "which file loads the tasks?".

## Technologies

- Python 3.12
- FastAPI
- SQLite
- SQLAlchemy
- Pydantic
- OpenAI (optional)
- Pytest
- Docker
- Docker Compose

## Architecture

The codebase stays intentionally small, with each module handling a single concern:

- `app/main.py`: FastAPI app setup and HTTP endpoints
- `app/services/file_loader.py`: supported file discovery and loading
- `app/services/chunker.py`: file chunking logic
- `app/services/indexer.py`: document and chunk persistence
- `app/services/retrieval.py`: simple relevance-based retrieval
- `app/services/answering.py`: simulated or OpenAI-backed answers
- `examples/sample_project`: sample project used for indexing demos
- `tests/`: automated tests for the main flow

## How to install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev]
```

## How to run

```bash
uvicorn app.main:app --reload
```

The API will be available at:

- `http://127.0.0.1:8000`
- `http://127.0.0.1:8000/docs`

## How to start with Docker Compose

```bash
docker compose up --build
```

The compose setup:

- builds the image from the local `Dockerfile`
- exposes the API on port `8000`
- mounts `./examples` into the container so you can change sample projects locally
- persists SQLite data in a named Docker volume

To stop it:

```bash
docker compose down
```

## How to index the sample project

```bash
curl -X POST http://127.0.0.1:8000/index \
  -H "Content-Type: application/json" \
  -d '{"project_path":"sample_project"}'
```

Example response:

```json
{
  "project_name": "sample_project",
  "indexed_files": [
    "README.md",
    "main.py",
    "notes.txt",
    "summary.ts",
    "tasks.txt",
    "utils.js"
  ],
  "total_chunks": 6,
  "skipped_files": []
}
```

## How to ask questions

Without OpenAI, the API returns a simulated answer based on the most relevant chunks:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"project_name":"sample_project","question":"How is the repository summary generated?"}'
```

If you want to use OpenAI, set the environment variables first:

```bash
export OPENAI_API_KEY="your-key"
export OPENAI_MODEL="gpt-5.5"
```

## Docker

Build the image directly:

```bash
docker build -t ai-coding-assistant-demo .
```

Run the container directly:

```bash
docker run --rm -p 8000:8000 ai-coding-assistant-demo
```

## Screenshots

### Indexing the sample project

![Indexing the sample project](docs/screenshots/indexing.png)

### Asking a question and viewing the response

![Asking a question and viewing the response](docs/screenshots/ask-response.png)

## Deploy

- Placeholder: [https://your-deploy-url.example.com](https://your-deploy-url.example.com)

## Challenges and solutions

- Keeping persistence simple without overengineering: SQLite plus SQLAlchemy was enough
  for local chunk storage.
- Supporting useful retrieval without embeddings: a small term-based ranking strategy
  keeps the demo lightweight and functional.
- Making AI optional: the answering layer automatically falls back to a simulated mode
  when `OPENAI_API_KEY` is missing or the OpenAI request fails.

## Future improvements

- Add embeddings for semantic search
- Support partial reindexing by file
- Add folder and extension filters
- Show file diffs between indexing runs
- Add a simple web UI for indexing and asking questions

## Automated tests

```bash
pytest
```

The tests cover:

- indexing the sample project
- rejecting paths outside `examples/`
- asking a question and returning references

## Author

- Gabriel Quintino
- LinkedIn: [add LinkedIn](https://www.linkedin.com/in/seu-linkedin)
- Email: [add email](mailto:seu-email@example.com)
