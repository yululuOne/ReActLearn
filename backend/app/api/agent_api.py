from fastapi import APIRouter
from app.schemas.agent_schema import AgentChatRequest, AgentChatResponse
from app.agent.controller import AgentController
from app.agent.llm_client import LLMClient

router = APIRouter()
llm_client = LLMClient()
agent_controller = AgentController(llm_client)


@router.post("/chat")
async def chat(request: AgentChatRequest):
    result = await agent_controller.run(request.session_id, request.message)
    return {
        "code": 200,
        "message": "success",
        "data": result,
    }