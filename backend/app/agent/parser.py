import json


class ReactParser:
    def parse(self, text: str) -> dict:
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return {
                "type": "final",
                "thought": "模型输出不是合法 JSON。",
                "final_answer": text,
            }

        if "final_answer" in data:
            data["type"] = "final"
            return data

        if "action" in data:
            data["type"] = "action"
            return data

        return {
            "type": "final",
            "thought": "无法识别模型输出。",
            "final_answer": text,
        }