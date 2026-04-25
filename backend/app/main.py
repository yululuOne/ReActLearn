from fastapi import FastAPI
from app.api.agent_api import router as agent_router
from app.api.config_api import router as config_router

app = FastAPI()

app.include_router(agent_router, prefix="/api/agent", tags=["agent"])
app.include_router(config_router, prefix="/api/config", tags=["config"])