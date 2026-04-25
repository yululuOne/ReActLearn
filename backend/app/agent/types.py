from pydantic import BaseModel
from typing import Literal


class ActionResult(BaseModel):
    type: Literal["action", "final"]
    thought: str | None = None
    action: str | None = None
    action_input: dict | None = None
    final_answer: str | None = None


class ToolCallResult(BaseModel):
    tool_name: str
    tool_input: dict
    observation: str