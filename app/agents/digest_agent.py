from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

from app.config import settings


class DigestOutput(BaseModel):
    title: str = Field(description="Catchy, specific headline, max 12 words")
    summary: str = Field(description="150-250 word summary: what happened, "
                                     "why it matters, key technical details")


PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are an AI news editor. Given raw article content, produce an "
     "attractive headline and a concise, technically accurate summary. "
     "No hype; concrete facts and numbers when present."),
    ("human", "Source: {source}\nOriginal title: {title}\n\nContent:\n{content}"),
])


class DigestAgent:
    def __init__(self):
        llm = ChatGoogleGenerativeAI(
            model=settings.LLM_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.3,
        )
        # prompt | llm-with-schema : LCEL pipe — output is a DigestOutput, not text
        self.chain = PROMPT | llm.with_structured_output(DigestOutput)

    def create_digest(self, source: str, title: str, content: str) -> DigestOutput:
        return self.chain.invoke({
            "source": source,
            "title": title,
            "content": content[:15000],  # stay well inside context/cost limits
        })


if __name__ == "__main__":
    d = DigestAgent().create_digest(
        "test", "Some AI news",
        "Anthropic released a new model today with improved reasoning. "
        "It scores 95 on SWE-bench and is available via API.",
    )
    print(d.title, "\n", d.summary)