import json


class ReactParser:
    def parse(self, text: str) -> dict:
        try:
            # 控制器期望拿到结构化 JSON，因此先尝试解析模型输出。
            data = json.loads(text)
        except json.JSONDecodeError:
            # 如果 JSON 解析失败，就优雅降级：把原始文本当作最终答案返回。
            return {
                "type": "final",
                "thought": "模型输出不是合法 JSON。",
                "final_answer": text,
            }

        if "final_answer" in data:
            # 出现 final_answer 说明 Agent 已经完成，可以直接回复用户。
            data["type"] = "final"
            return data

        if "action" in data:
            # 出现 action 说明 Agent 希望控制器先执行一个工具。
            data["type"] = "action"
            return data

        # 即使 JSON 结构不符合预期，也兜底成安全的最终响应，避免程序直接报错。
        return {
            "type": "final",
            "thought": "无法识别模型输出。",
            "final_answer": text,
        }