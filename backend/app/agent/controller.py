from app.agent.prompt_builder import PromptBuilder
from app.agent.parser import ReactParser
from app.agent.memory import memory_store
from app.tools.registry import tool_registry, get_tools_description


class AgentController:
    def __init__(self, llm_client):
        # 控制器负责调度整个 ReAct 闭环，而 llm_client 只负责与模型 API 通信。
        self.llm_client = llm_client
        # PromptBuilder 会把当前状态组织成给模型的严格指令。
        self.prompt_builder = PromptBuilder()
        # Parser 负责把模型返回的原始文本解析成 action 或 final_answer。
        self.parser = ReactParser()
        # 最大步数是保险丝，用来防止 Agent 无限循环。
        self.max_steps = 5

    async def run(self, session_id: str, user_message: str) -> dict:
        # trace 会返回给前端，用来展示每一步推理轨迹。
        trace = []

        for step in range(1, self.max_steps + 1):
            # memory 表示当前会话的短期上下文，是下一轮推理的重要输入。
            memory = memory_store.get(session_id)
            # 模型必须先知道有哪些工具，才能决定下一步要不要调用工具。
            tools_desc = get_tools_description()

            # 组装 prompt，把用户问题、历史 observation 和工具协议一起交给模型。
            prompt = self.prompt_builder.build(
                user_message=user_message,
                memory=memory,
                tools_desc=tools_desc,
            )

            # 先向模型请求“下一步决策”，再把返回值标准化为结构化数据。
            llm_text = await self.llm_client.chat(prompt)
            parsed = self.parser.parse(llm_text)

            if parsed["type"] == "final":
                # 如果模型已经给出最终答案，就立刻结束闭环，但仍要把最后一步写入 trace。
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
                # 模型在这一轮选择了一个工具，并给出了该工具的输入参数。
                tool_name = parsed["action"]
                tool_input = parsed.get("action_input", {})

                # 根据工具名找到对应的 Python 实现。
                tool = tool_registry.get(tool_name)

                if not tool:
                    # 如果模型编造了一个不存在的工具，也把错误信息作为 observation 返回给下一轮。
                    observation = f"工具 {tool_name} 不存在。"
                else:
                    # 真正执行工具，并把返回结果作为下一轮推理的 observation。
                    observation = await tool.run(**tool_input)

                # 这一条记录就是一次完整的 ReAct 步骤：Thought -> Action -> Observation。
                item = {
                    "step": step,
                    "thought": parsed.get("thought"),
                    "action": tool_name,
                    "action_input": tool_input,
                    "observation": observation,
                }

                trace.append(item)
                # 把 observation 持久化到 memory，让下一轮 prompt 能接着当前结果继续推理。
                memory_store.add(session_id, item)

        # 如果模型始终没有收敛出最终答案，就在达到最大步数后强制停止。
        return {
            "answer": "Agent 已达到最大推理轮数，自动停止。",
            "trace": trace,
        }