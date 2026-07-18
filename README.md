# AI News Aggregator

A full-stack AI news aggregator. It scrapes AI news from OpenAI's blog, Anthropic's blog, and YouTube channels, summarizes and ranks them with LLM agents, and serves them as a tile dashboard where each story can be explored through a RAG-powered chat.

## Architecture

- **Backend** — FastAPI + SQLAlchemy + Postgres (pgvector). LangChain agents (Gemini) generate digests, curate/rank them, and answer chat questions grounded in embedded digest content.
- **Frontend** — React (Vite + TypeScript). JWT login, digest tiles, and a per-topic chat panel.

```
app/
  scrapers/    # OpenAI blog, Anthropic blog, YouTube transcripts
  agents/      # digest, curator, and chat (RAG) agents
  services/    # digest/curator/embedding processing
  pipeline/    # end-to-end pipeline runners
  api/         # FastAPI routers: auth, articles, digests, chat, pipeline
  database/    # models, repository, pgvector setup
frontend/      # React app
docker/        # local Postgres (pgvector) compose file
```

## Local development

### Prerequisites

- Python 3.12+ with [uv](https://docs.astral.sh/uv/)
- Node 20+
- Docker (for local Postgres)

### Backend

```bash
# 1. Start Postgres with pgvector
docker compose -f docker/docker-compose.yml up -d

# 2. Configure environment — create .env in the repo root:
#    GEMINI_API_KEY=...
#    JWT_SECRET=...
#    DATABASE_URL=postgresql://postgres:postgres@localhost:5433/ai_news_aggregator

# 3. Install deps, create tables, seed users
uv sync
uv run python -m app.database.create_tables
uv run python -m app.scripts.seed_users you@example.com yourpassword

# 4. Run the pipeline to scrape + digest + embed the latest news
uv run python -m app.pipeline.runner

# 5. Start the API
uv run uvicorn app.api.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev     # http://localhost:5173, expects the API on http://localhost:8000
```

Set `VITE_API_URL` in `frontend/.env` to point at a different API host (see `frontend/.env.example`).

## Deployment (free tier)

- **Database**: [Neon](https://neon.tech) free Postgres — pgvector supported (`CREATE EXTENSION vector`).
- **Backend**: [Render](https://render.com) free web service — config in `render.yaml`. Set `GEMINI_API_KEY`, `JWT_SECRET`, `DATABASE_URL` (Neon connection string), and `FRONTEND_ORIGINS` (your Vercel URL).
- **Frontend**: [Vercel](https://vercel.com) — root directory `frontend`, framework Vite. Set `VITE_API_URL` to the Render URL.

Note: Render's free tier spins the service down after ~15 minutes of inactivity, so the first request after idle takes ~30–60 seconds.
