import httpx
from app.core.config import settings


class LLMClient:
    async def chat(self, prompt: str) -> str:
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
            return data["choices"][0]["message"]["content"]