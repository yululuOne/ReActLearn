from fastapi import APIRouter
from app.core.config import settings

router = APIRouter()


@router.get("")
async def get_config():
    return {
        "llm_configured": bool(settings.LLM_API_KEY),
        "deepseek_configured": bool(settings.DEEPSEEK_API_KEY),
        "weather_configured": bool(settings.WEATHER_API_KEY),
    }