from datetime import datetime


class TimeTool:
    name = "get_current_time"
    description = "获取当前服务器时间"

    async def run(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")