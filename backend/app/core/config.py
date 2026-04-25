from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    LLM_API_KEY: str | None = None
    LLM_API_BASE_URL: str | None = None
    LLM_MODEL: str = "gpt-4o-mini"

    DEEPSEEK_API_KEY: str | None = None
    DEEPSEEK_API_BASE_URL: str = "https://api.deepseek.com/v1"
    DEEPSEEK_MODEL: str = "deepseek-chat"

    WEATHER_API_KEY: str | None = None
    WEATHER_API_BASE_URL: str = "https://api.openweathermap.org/data/2.5/weather"

    class Config:
        env_file = ".env"


settings = Settings()