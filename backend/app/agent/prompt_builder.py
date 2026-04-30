class PromptBuilder:
    def build(self, user_message: str, memory: list[dict], tools_desc: str) -> str:
        # 这个 prompt 本质上是给模型的执行协议：
        # 它同时描述了可用工具、必须遵守的 JSON 结构，以及当前上下文。
        return f"""
你是一个 ReAct Agent。

你必须严格使用 JSON 输出。

你可以使用以下工具：

{tools_desc}

输出格式一：调用工具
{{
  "thought": "你的思考",
  "action": "工具名",
  "action_input": {{
    "参数名": "参数值"
  }}
}}

输出格式二：最终回答
{{
  "thought": "你的思考",
  "final_answer": "最终回答"
}}

历史记录：
{memory}

用户问题：
{user_message}
"""