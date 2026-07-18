# ai-news-aggregator
AI news aggregator with RAG chatbot — FastAPI, LangChain + Gemini, pgvector semantic search, JWT auth. Scrapes OpenAI/Anthropic blogs &amp; YouTube daily.
# AI News Aggregator

Personalized AI news pipeline with a RAG chatbot. Scrapes OpenAI and Anthropic blogs plus AI YouTube channels daily, summarizes and ranks everything with LLM agents against a user profile, and lets you chat with the news archive using retrieval-augmented generation over pgvector.

> **Status:** Backend complete and running locally. React frontend and serverless AWS deployment (Lambda + Neon + Vercel) in progress.

## Architecture

```mermaid
flowchart TD
    A[News sources<br/>YouTube RSS · OpenAI blog · Anthropic blog] --> B[Daily pipeline<br/>scrape → digest → embed → curate]
    B --> C[(PostgreSQL + pgvector<br/>articles · digests · embeddings)]
    D[React frontend<br/>news tiles + chat] --> E[FastAPI<br/>JWT auth · REST]
    E --> C
    E --> F[RAG chat agent<br/>LangChain + Gemini]
    F --> C
    B -.LLM calls.-> G[Gemini API]
    F -.LLM calls.-> G
```

Two independent flows share one database:

1. **Data generation** (batch, daily): scrapers pull articles and video transcripts → a digest agent writes a headline + summary per article → digests are embedded into pgvector → a curator agent ranks everything against a user interest profile.
2. **Data display & QA** (real-time): FastAPI serves ranked digests and raw articles; a chat endpoint embeds the user's question, retrieves the nearest digests by cosine similarity, and answers grounded in them with source citations.

## Features

- **Three scrapers** — YouTube (RSS + transcripts), OpenAI blog (RSS), Anthropic blog (RSS + full-page HTML → markdown)
- **Idempotent pipeline** — every stage diffs against the database, so re-runs and crash recovery are free; no article is ever sent to the LLM twice
- **LLM agents with structured outputs** — digest, curator, and chat agents built on LangChain + Gemini with Pydantic-validated responses
- **RAG chat** — pgvector cosine similarity search inside Postgres; grounded prompting that refuses to answer beyond retrieved context; per-article chat mode
- **Personalized ranking** — curator agent scores and ranks all digests against a configurable user profile, with per-article reasoning
- **JWT auth** — bcrypt password hashing, closed user base (seeded, no public registration by design)

## Tech stack

| Layer | Tech |
|---|---|
| API | FastAPI, Pydantic, Mangum (Lambda-ready) |
| AI | LangChain, Gemini (chat + embeddings) |
| Database | PostgreSQL 16 + pgvector, SQLAlchemy |
| Scraping | feedparser, BeautifulSoup, markdownify, youtube-transcript-api |
| Auth | PyJWT, bcrypt |
| Tooling | uv, Docker Compose |

## Quickstart

Requirements: Python 3.12+, [uv](https://docs.astral.sh/uv), Docker.

```bash
git clone https://github.com/YOUR_USERNAME/ai-news-aggregator.git
cd ai-news-aggregator
uv sync

# configure secrets
cp example.env .env        # fill in GEMINI_API_KEY, JWT_SECRET

# start Postgres (pgvector)
docker compose -f docker/docker-compose.yml up -d

# create tables and run the pipeline
uv run python -m app.database.create_tables
uv run python -m app.pipeline.daily_runner

# create a user and start the API
uv run python -m app.scripts.seed_users you@example.com yourpassword
uv run uvicorn app.api.main:app --reload
```

Interactive API docs at `http://localhost:8000/docs`.

## API

| Endpoint | Auth | Description |
|---|---|---|
| `POST /auth/login` | — | Get a JWT |
| `GET /digests` | — | Ranked, summarized articles |
| `GET /articles?source=` | — | All scraped articles per source |
| `POST /chat` | JWT | RAG chat over the news archive |
| `POST /pipeline/run` | JWT | Trigger the pipeline |

## Design decisions

- **pgvector over a dedicated vector DB** — the data already lives in Postgres; one store, SQL metadata filtering, no extra service.
- **One vector per digest, no chunking** — digests are short summaries; chunking adds complexity without retrieval gains at this document size.
- **ORM models and API schemas decoupled** — what's stored and what's exposed are different shapes that evolve independently.
- **Closed registration** — a fixed user base seeded by script; the cheapest defense against bots draining LLM quota is an attack surface that doesn't exist.
- **Free-tier LLM as a design constraint** — Gemini's free tier caps worst-case abuse at "quota exhausted," never a surprise bill.

## Roadmap

- [ ] React frontend — Netflix-style tile grid, per-article RAG chat
- [ ] Serverless deploy — AWS Lambda (API), Neon (Postgres + pgvector), Vercel (frontend), GitHub Actions (daily pipeline cron)
- [ ] Per-user chat rate limiting
- [ ] 7-day ranking window for the curator

## Acknowledgements

Architecture inspired by a live-coding tutorial project; rebuilt from scratch and extended with pgvector RAG, Gemini, JWT auth, and a serverless deployment design. Built with an AI-assisted workflow.
