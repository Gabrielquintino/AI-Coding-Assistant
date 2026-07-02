# ai-coding-assistant-demo

[Read in English](README.md)

Uma API pequena em FastAPI que indexa arquivos de um projeto local, salva chunks em
SQLite e responde perguntas sobre a base de codigo usando um modo simulado ou OpenAI
quando `OPENAI_API_KEY` estiver configurada.

## O que o projeto faz

- Indexa arquivos de uma pasta dentro de `examples/`
- Suporta arquivos `.py`, `.js`, `.ts`, `.md` e `.txt`
- Divide o conteudo em chunks com contexto de linhas
- Salva documentos e chunks em SQLite
- Expoe `POST /index` para indexar um projeto
- Expoe `POST /ask` para responder perguntas sobre o codigo indexado
- Retorna tambem os arquivos e chunks usados como referencia

## Caso de uso

Esse projeto foi pensado para ajudar quem precisa entender rapidamente uma base de
codigo. Em vez de abrir muitos arquivos manualmente, voce indexa um projeto local e
faz perguntas como "onde a aplicacao monta o resumo?" ou "qual arquivo le as tasks?".

## Tecnologias usadas

- Python 3.12
- FastAPI
- SQLite
- SQLAlchemy
- Pydantic
- OpenAI (opcional)
- Pytest
- Docker
- Docker Compose

## Arquitetura

O projeto foi mantido enxuto, mas separado em responsabilidades claras:

- `app/main.py`: inicializacao da API e endpoints HTTP
- `app/services/file_loader.py`: descoberta e leitura de arquivos suportados
- `app/services/chunker.py`: logica de divisao em chunks
- `app/services/indexer.py`: persistencia de documentos e chunks
- `app/services/retrieval.py`: busca simples por relevancia textual
- `app/services/answering.py`: resposta simulada ou via OpenAI
- `examples/sample_project`: projeto de exemplo para indexacao
- `tests/`: testes automatizados do fluxo principal

## Como instalar

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

No Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev]
```

## Como rodar

```bash
uvicorn app.main:app --reload
```

A API fica disponivel em:

- `http://127.0.0.1:8000`
- `http://127.0.0.1:8000/docs`

## Como iniciar com Docker Compose

```bash
docker compose up --build
```

O compose:

- faz o build da imagem usando o `Dockerfile` local
- expoe a API na porta `8000`
- monta `./examples` dentro do container para voce alterar os projetos localmente
- persiste o SQLite em um volume nomeado do Docker

Para parar:

```bash
docker compose down
```

## Como indexar o projeto exemplo

```bash
curl -X POST http://127.0.0.1:8000/index \
  -H "Content-Type: application/json" \
  -d '{"project_path":"sample_project"}'
```

Exemplo de resposta:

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

## Como fazer perguntas

Sem OpenAI, a API responde com um resumo simulado baseado nos chunks mais relevantes:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"project_name":"sample_project","question":"How is the repository summary generated?"}'
```

Se quiser usar OpenAI, configure antes:

```bash
export OPENAI_API_KEY="sua-chave"
export OPENAI_MODEL="gpt-5.5"
```

## Docker

Build da imagem:

```bash
docker build -t ai-coding-assistant-demo .
```

Executar container:

```bash
docker run --rm -p 8000:8000 ai-coding-assistant-demo
```

## Screenshots

### Indexacao do projeto de exemplo

![Indexacao do projeto de exemplo](docs/screenshots/indexing.png)

### Pergunta e visualizacao da resposta

![Pergunta e visualizacao da resposta](docs/screenshots/ask-response.png)

## Deploy

- Placeholder: [https://your-deploy-url.example.com](https://your-deploy-url.example.com)

## Desafios enfrentados e solucoes

- Persistencia simples sem aumentar a complexidade: SQLite com SQLAlchemy resolveu bem
  o armazenamento local dos chunks.
- Resposta sem embeddings: foi usada uma estrategia pequena de ranking por termos para
  manter o projeto funcional e leve.
- Integracao opcional com IA: a camada de resposta faz fallback automatico para o modo
  simulado quando `OPENAI_API_KEY` nao existe ou a chamada falha.

## Melhorias futuras

- Adicionar embeddings para busca semantica real
- Permitir reindexacao parcial por arquivo
- Incluir filtros por extensao e por pasta
- Exibir diff de arquivos alterados entre indexacoes
- Adicionar interface web simples para upload e consulta

## Testes automatizados

```bash
pytest
```

Os testes cobrem:

- indexacao do projeto exemplo
- validacao de caminho fora de `examples/`
- pergunta com retorno de referencias

## Autor

- Gabriel Quintino
- LinkedIn: [adicionar LinkedIn](https://www.linkedin.com/in/seu-linkedin)
- Email: [adicionar email](mailto:seu-email@example.com)
