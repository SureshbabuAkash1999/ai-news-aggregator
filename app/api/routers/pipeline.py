from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.pipeline.daily_runner import run_daily_pipeline

router = APIRouter(prefix="/pipeline", tags=["pipeline"])


@router.post("/run")
def trigger_pipeline(hours: int = 24, email: str = Depends(get_current_user)):
    return run_daily_pipeline(hours=hours)