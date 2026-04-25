from app.tools.weather_tool import WeatherTool
from app.tools.time_tool import TimeTool


tool_registry = {
    "get_weather": WeatherTool(),
    "get_current_time": TimeTool(),
}


def get_tools_description() -> str:
    return "\n".join(
        [
            f"- {tool.name}: {tool.description}"
            for tool in tool_registry.values()
        ]
    )