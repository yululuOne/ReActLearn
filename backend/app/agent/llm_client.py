import httpx
from app.core.config import settings


class LLMClient:
    async def chat(self, prompt: str) -> str:
        # 优先使用 DeepSeek 配置；如果没有，再回退到通用的 OpenAI 兼容配置。
        if settings.DEEPSEEK_API_KEY:
            api_key = settings.DEEPSEEK_API_KEY
            base_url = settings.DEEPSEEK_API_BASE_URL
            model = settings.DEEPSEEK_MODEL
        elif settings.LLM_API_KEY:
            api_key = settings.LLM_API_KEY
            base_url = settings.LLM_API_BASE_URL or "https://api.openai.com/v1"
            model = settings.LLM_MODEL
        else:
            raise ValueError("No LLM API key configured (DEEPSEEK_API_KEY or LLM_API_KEY)")

        async with httpx.AsyncClient(timeout=60) as client:
            # 把完整 prompt 作为一条 user message 发送给兼容 chat completions 的接口。
            resp = await client.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                },
            )
            resp.raise_for_status()
            data = resp.json()
            # 控制器后面只需要 assistant 返回的文本内容，再交给 parser 解析即可。
            return data["choices"][0]["message"]["content"]