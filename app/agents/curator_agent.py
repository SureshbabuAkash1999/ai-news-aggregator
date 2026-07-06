from typing import List

from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

from app.config import settings
from app.profiles.user_profile import USER_PROFILE


class RankedArticle(BaseModel):
    digest_id: str = Field(description="The digest id exactly as given")
    relevance_score: float = Field(ge=0, le=10)
    rank: int = Field(ge=1, description="1 = most relevant, unique per article")
    reasoning: str = Field(description="One sentence: why this rank")


class RankedList(BaseModel):
    articles: List[RankedArticle]


PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a news curator. Rank articles by relevance to this reader:\n"
     "{profile}\n"
     "Score 0-10 (relevance), rank 1..N with no ties. Every input article "
     "must appear exactly once in the output."),
    ("human", "Articles:\n\n{articles}"),
])


class CuratorAgent:
    def __init__(self):
        llm = ChatGoogleGenerativeAI(
            model=settings.LLM_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0,
        )
        self.chain = PROMPT | llm.with_structured_output(RankedList)

    def rank(self, digests: List[dict]) -> RankedList:
        articles_text = "\n\n".join(
            f"id: {d['id']}\ntitle: {d['title']}\nsummary: {d['summary'][:300]}"
            for d in digests
        )
        return self.chain.invoke({
            "profile": USER_PROFILE,
            "articles": articles_text,
        })