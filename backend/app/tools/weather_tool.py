import httpx
from app.core.config import settings


class WeatherTool:
    name = "get_weather"
    description = "根据城市名称获取真实天气，例如 city=Tokyo"

    async def run(self, city: str) -> str:
        if not settings.WEATHER_API_KEY:
            return "天气 API Key 未配置。"

        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                settings.WEATHER_API_BASE_URL,
                params={
                    "q": city,
                    "appid": settings.WEATHER_API_KEY,
                    "units": "metric",
                    "lang": "zh_cn",
                },
            )
            resp.raise_for_status()
            data = resp.json()

        weather = data["weather"][0]["description"]
        temp = data["main"]["temp"]
        return f"{city} 当前天气：{weather}，温度 {temp}°C"