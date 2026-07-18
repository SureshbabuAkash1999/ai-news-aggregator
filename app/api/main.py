import os

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum

from app.api.routers import articles, auth, chat, digests, pipeline

app = FastAPI(title="AI News Aggregator")

# Deployed frontend origin(s), comma-separated (e.g. https://my-app.vercel.app)
extra_origins = [o for o in os.getenv("FRONTEND_ORIGINS", "").split(",") if o]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", *extra_origins],
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (auth.router, articles.router, digests.router, chat.router, pipeline.router):
    app.include_router(r)


@app.get("/health")
def health():
    return {"status": "ok"}


handler = Mangum(app)  # Lambda entrypoint — unused locally