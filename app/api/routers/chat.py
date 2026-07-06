from fastapi import APIRouter, Depends

from app.agents.chat_agent import ChatAgent
from app.api.deps import get_current_user
from app.api.schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["chat"])
_agent = None


def get_agent() -> ChatAgent:
    global _agent  # lazy singleton — built once per process, not per request
    if _agent is None:
        _agent = ChatAgent()
    return _agent


@router.post("", response_model=ChatResponse)
def chat(body: ChatRequest, email: str = Depends(get_current_user)):
    answer, sources = get_agent().chat(body.message, body.history, body.digest_id)
    return ChatResponse(answer=answer, sources=sources)