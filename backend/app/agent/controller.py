from app.agent.prompt_builder import PromptBuilder
from app.agent.parser import ReactParser
from app.agent.memory import memory_store
from app.tools.registry import tool_registry, get_tools_description


class AgentController:
    def __init__(self, llm_client):
        self.llm_client = llm_client
        self.prompt_builder = PromptBuilder()
        self.parser = ReactParser()
        self.max_steps = 5

    async def run(self, session_id: str, user_message: str) -> dict:
        trace = []

        for step in range(1, self.max_steps + 1):
            memory = memory_store.get(session_id)
            tools_desc = get_tools_description()

            prompt = self.prompt_builder.build(
                user_message=user_message,
                memory=memory,
                tools_desc=tools_desc,
            )

            llm_text = await self.llm_client.chat(prompt)
            parsed = self.parser.parse(llm_text)

            if parsed["type"] == "final":
                trace.append({
                    "step": step,
                    "thought": parsed.get("thought"),
                    "final_answer": parsed.get("final_answer"),
                })

                return {
                    "answer": parsed.get("final_answer"),
                    "trace": trace,
                }

            if parsed["type"] == "action":
                tool_name = parsed["action"]
                tool_input = parsed.get("action_input", {})

                tool = tool_registry.get(tool_name)

                if not tool:
                    observation = f"工具 {tool_name} 不存在。"
                else:
                    observation = await tool.run(**tool_input)

                item = {
                    "step": step,
                    "thought": parsed.get("thought"),
                    "action": tool_name,
                    "action_input": tool_input,
                    "observation": observation,
                }

                trace.append(item)
                memory_store.add(session_id, item)

        return {
            "answer": "Agent 已达到最大推理轮数，自动停止。",
            "trace": trace,
        }