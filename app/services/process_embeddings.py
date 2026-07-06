from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.config import settings
from app.database.repository import Repository


def process_embeddings() -> dict:
    repo = Repository()
    embedder = GoogleGenerativeAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
        )
    pending = repo.get_digests_without_embedding()
    if not pending:
        repo.close()
        return {"embedded": 0}

    texts = [f"{d.title}\n{d.summary}" for d in pending]
    vectors = embedder.embed_documents(texts, output_dimensionality=768)

    for digest, text, vector in zip(pending, texts, vectors):
        repo.create_embedding(
            digest_id=digest.id, embedding=vector, content=text,
            source=digest.article_type, published_at=digest.created_at,
        )
    repo.close()
    return {"embedded": len(pending)}


if __name__ == "__main__":
    print(process_embeddings())