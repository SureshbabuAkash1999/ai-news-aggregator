from typing import List, Optional, Tuple

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import (ChatGoogleGenerativeAI,
                                    GoogleGenerativeAIEmbeddings)

from app.config import settings
from app.database.repository import Repository

PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are an AI news assistant. Answer ONLY from the provided context "
     "articles. If the answer isn't in them, say so plainly. Cite article "
     "titles when you use them. Be concise.\n\nContext:\n{context}"),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])


class ChatAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=settings.LLM_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.2,
        )
        self.embedder = GoogleGenerativeAIEmbeddings(
                    model=settings.EMBEDDING_MODEL,
                    google_api_key=settings.GEMINI_API_KEY,
                )
        self.chain = PROMPT | self.llm

    def _retrieve(self, repo: Repository, question: str,
                  digest_id: Optional[str]) -> List:
        """RAG step: embed the question, find nearest digests in pgvector."""
        qvec = self.embedder.embed_query(question, output_dimensionality=768)
        hits = repo.similarity_search(qvec, k=5, exclude_id=digest_id)
        digests = [repo.get_digest(h.digest_id) for h in hits]
        if digest_id:  # tile chat: that article is always context, first
            focused = repo.get_digest(digest_id)
            digests = [focused] + digests[:3] if focused else digests
        return [d for d in digests if d]

    def chat(self, question: str, history: List[dict],
             digest_id: Optional[str] = None) -> Tuple[str, List[dict]]:
        repo = Repository()
        digests = self._retrieve(repo, question, digest_id)
        repo.close()

        context = "\n\n".join(
            f"[{d.title}]({d.url})\n{d.summary}" for d in digests
        ) or "No relevant articles found."

        answer = self.chain.invoke({
            "context": context,
            "history": [(m["role"], m["content"]) for m in history[-10:]],
            "question": question,
        })
        sources = [{"title": d.title, "url": d.url} for d in digests]
        return answer.content, sources


if __name__ == "__main__":
    agent = ChatAgent()
    answer, sources = agent.chat("What did Anthropic announce recently?", [])
    print(answer, "\n\nSOURCES:", [s["title"] for s in sources])