from pydantic import BaseModel


class AgentChatRequest(BaseModel):
    session_id: str = "default"
    message: str


class AgentChatResponse(BaseModel):
    answer: str
    trace: list[dict]