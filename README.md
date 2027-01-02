# P_AI - Enterprise Knowledge Retrieval System

Built to demonstrate backend engineering for enterprise RAG workflows using FastAPI, PostgreSQL/pgvector, AWS S3, and AWS Bedrock.

## Overview
P_AI ingests PDF documents, stores source files in S3, extracts and chunks text, generates vector embeddings, and serves retrieval-augmented answers through API endpoints.

The project is designed as a practical backend MVP for internal knowledge retrieval use cases.

## Core Features
- PDF ingestion pipeline (`/ingest/file`)
  - Upload PDF
  - Store original file in S3
  - Extract text (PyMuPDF with pdfminer fallback)
  - Clean OCR artifacts
  - Chunk text into retrieval units
  - Create embeddings via Bedrock Titan
  - Persist documents/chunks/embeddings in PostgreSQL (pgvector)
- Retrieval and answering
  - `POST /query/search`: vector retrieval only
  - `POST /query/query`: retrieval + Bedrock generation
- Configurable model/provider setup via environment variables
- Support for AWS profile-based local development

## Architecture
### Ingest Flow
1. Client uploads a PDF to `POST /ingest/file`
2. API stores bytes in S3
3. API extracts text from PDF and cleans OCR noise
4. API chunks text
5. API generates embeddings per chunk
6. API saves `documents`, `chunks`, and `embeddings`

### Query Flow
1. Client submits question to `POST /query/query`
2. API embeds the question
3. API retrieves top-k nearest chunks using pgvector distance (`<->`)
4. API builds a grounded prompt from snippets
5. API generates answer with Bedrock LLM
6. API returns answer + snippets

## Tech Stack
- FastAPI
- SQLAlchemy
- PostgreSQL + pgvector
- AWS S3
- AWS Bedrock (Titan embeddings + configurable chat model)
- PyMuPDF / pdfminer.six

## Repository Structure
- `backend/app/main.py` - FastAPI app setup and router registration
- `backend/app/routers/ingest.py` - ingestion API
- `backend/app/routers/query.py` - search/query APIs
- `backend/app/models.py` - SQLAlchemy models (`documents`, `chunks`, `embeddings`)
- `backend/app/services/embeddings.py` - Bedrock embedding service
- `backend/app/services/retriever.py` - pgvector nearest-neighbor retrieval
- `backend/app/services/generator.py` - Bedrock generation + prompting
- `backend/app/services/pdf.py` - PDF text extraction/cleaning
- `backend/app/services/chunker.py` - safe chunking logic
- `backend/app/services/s3.py` - S3 upload/read helpers
- `backend/.env.example` - environment template

## Prerequisites
- Python 3.11+
- PostgreSQL with `pgvector` extension enabled
- AWS credentials with access to:
  - S3 bucket
  - Bedrock runtime (embed + generation models)

## Environment Setup
Create and edit env file:

```bash
cd backend
cp .env.example .env
```

Set required values in `.env`:
- `DB_URL`
- `S3_BUCKET`
- `AWS_REGION`
- `BEDROCK_REGION`
- `BEDROCK_EMBED_MODEL`
- `BEDROCK_CHAT_MODEL`
- `AWS_PROFILE` (optional for local profile-based auth)

## Local Run
From project root:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload --port 8080
```

Health check:

```bash
curl http://127.0.0.1:8080/healthz
```

## Run It Locally Without AWS
Answers Markdown notes with free models through [Ollama](https://ollama.com). Needs Docker and Ollama running.

```bash
docker run -d --name p-ai-db -e POSTGRES_PASSWORD=local -e POSTGRES_DB=p_ai \
  -p 127.0.0.1:5433:5432 pgvector/pgvector:pg17
ollama pull bge-m3
ollama pull gemma3:4b
```

In `backend/.env`:

```bash
DB_URL=postgresql+psycopg2://postgres:local@localhost:5433/p_ai
S3_BUCKET=local
USE_LOCAL=true
NOTES_DIR=~/Documents/P_AI-notes
```

Start the app, then load the `.md` files in `NOTES_DIR`:

```bash
curl -X POST http://127.0.0.1:8080/notes/sync
```

PDF upload still needs S3.

## Evaluation
Questions with known answers over 56 made-up notes, in `backend/evals`. It uses its own database
(`p_ai_eval`) and compares versions that change one thing at a time.

```bash
cd backend
python evals/run.py                 # every version on the 57 practice questions
python evals/run.py --versions C    # one version, compared with saved runs of the others
python evals/run.py --hard --versions DE   # a quick look at 20 questions, mostly ones that went wrong
python evals/run.py --mixed --versions MC  # 30 questions on tables, logs, emails, lecture notes and more
python evals/run.py --locked        # 26 questions kept aside to check for overfitting
```

| Version | What changes |
| --- | --- |
| baseline | Chunks are cut at 700 characters before the model reads them |
| A | The model reads whole chunks |
| B | A, plus notes are split at blank lines, keep their titles, and come with a reading guide |
| C | B, plus five steps before each answer, including a check that the notes really answer it |
| EX | B, plus four solved examples in the prompt |
| M | B, with three loose rules instead of the full reading guide |
| MC | M, plus the two jobs done by code in DE |
| Q | B, with a newer chat model (`ollama pull qwen3.5:4b`, 3.3 GB) |
| DE | B, plus two jobs done by code: checking that a fact is about who or what was asked, and comparing or adding numbers |
| DE2, MC2 | DE and MC, but the model reads 10 pieces of the notes instead of 4, and when a check complains the model looks again and decides |
| M2 | M, but the model reads 10 pieces of the notes instead of 4. No checks or math by code |

The app runs as `baseline` by default. To use B, set `SNIPPET_MAX_CHARS=0` and `NOTES_LEGEND=true`
in `.env`, then sync again. For C, also set `ANSWER_STEPS=true`. For DE, set
`FACT_CHECK=true` and `CODE_MATH=true` instead. For EX, set
`ANSWER_EXAMPLES=true`. For M, set `SHORT_LEGEND=true`. For DE2 or MC2, set
`SECOND_LOOK=true` and `TOP_K=10`, with `FACT_CHECK` off. For Q, set `LOCAL_CHAT_MODEL=qwen3.5:4b` and `LOCAL_THINK=false`.

`CHUNKING` sets how notes are cut: `today`, `basic` (also at divider lines of any repeated symbol) or `full`
(also bold titles, headings as hints, and long topics at their gaps). `LINE_SEARCH=true` searches every line and
gives the model the piece it sits in. Sync again after changing either. `LINKED_PIECES` also shows the lines around
each found piece: `closest` (3 above and below) or `fading` (also 1 line from two pieces away). To test them, run
`python evals/run.py --versions M M.basic M.line M.full M.closest M.fading`. Each adds one step to the one before, and M2 has the same.

To see why an answer came out the way it did, run `python evals/explain.py 49 --version B`. It asks the
same question again with one piece of the notes removed each time.

To test on your own notes, run `python evals/mine.py`. Your local model drafts questions for you to check,
then `python evals/run.py --mine` scores them. Add `--seed 7` to rearrange copies of the notes first. All of
this stays in `~/Documents/P_AI-test`, outside the repository.

The plan, every decision, what we learned about the model and the results are in [docs](docs).

Results go to `evals/results/latest-compare.md`, and each run adds its scores to `evals/HISTORY.md`.

## Tests
The retrieval tests need a PostgreSQL database with `pgvector` available. They run in a
scratch schema inside a transaction that is rolled back, so existing tables are not touched.
Without `TEST_DB_URL` they are skipped.

```bash
cd backend
pip install -e ".[dev]"
TEST_DB_URL=postgresql+psycopg2://USER:PASSWORD@localhost:5432/DBNAME pytest
```

## API Endpoints
- `GET /healthz`
- `POST /ingest/file`
- `POST /notes/sync`
- `POST /query/search`
- `POST /query/query`

### Example: Ingest PDF
```bash
curl -X POST http://127.0.0.1:8080/ingest/file \
  -F "file=@sample.pdf"
```

### Example: Retrieval Only
```bash
curl -X POST http://127.0.0.1:8080/query/search \
  -H "Content-Type: application/json" \
  -d '{"query":"Summarize the key findings","top_k":4}'
```

### Example: Retrieval + Answer
```bash
curl -X POST http://127.0.0.1:8080/query/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What are the main conclusions?","top_k":4}'
```

## Data Model
- `documents`: source metadata (`title`, `s3_uri`, `mime`)
- `chunks`: chunk text and sequence number
- `embeddings`: pgvector embedding per chunk

## Current Limitations
- No auth/multi-tenant isolation (MVP)
- No background queue for large ingest jobs
- Minimal automated testing in current repo
- Prompting/retrieval evaluation pipeline not yet formalized

## Future Plans
- Add sentence-transformers fallback for local/offline embedding workflows
- Harden AWS deployment (ECS/EC2 + RDS + IAM least privilege)
- Add async/background ingestion for large files
- Add evaluation suite for retrieval quality and answer grounding
- Add API auth, rate limits, and observability

## License
MIT License (see `LICENSE`).
