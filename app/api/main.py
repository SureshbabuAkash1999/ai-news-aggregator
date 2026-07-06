from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum

from app.api.routers import articles, auth, chat, digests, pipeline

app = FastAPI(title="AI News Aggregator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # + Vercel URL in Phase 5
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (auth.router, articles.router, digests.router, chat.router, pipeline.router):
    app.include_router(r)


@app.get("/health")
def health():
    return {"status": "ok"}


handler = Mangum(app)  # Lambda entrypoint — unused locally