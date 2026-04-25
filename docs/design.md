下面这份就是你可以直接丢给 AI IDE 的设计文档。

---

# FastAPI ReAct Agent Demo 设计文档

## 1. 项目目标

实现一个**简单但完整的 ReAct Agent Demo**，用于展示：

```text
User Input
 → PromptBuilder
 → LLM
 → Parser
 → Tool Executor
 → Observation
 → Agent Loop
 → Final Answer
```

核心目标不是做复杂业务，而是把 ReAct 的本质跑通：

```text
思考 → 行动 → 观察 → 再思考 → 最终回答
```

---

# 2. 技术栈

## 后端

```text
Python 3.11+
FastAPI
Uvicorn
Poetry
Pydantic
httpx
python-dotenv
```

## 前端

```text
Vue 3
Vite
Element Plus
Axios
```

## 可选存储

第一版不接数据库。

使用：

```text
内存 dict 保存会话状态
.env 保存 API Key 配置
```

后续可升级：

```text
Redis：短期上下文
PostgreSQL：长期记忆 / 调用日志
```

---

# 3. 项目结构

```text
react-agent-demo/
├── backend/
│   ├── pyproject.toml
│   ├── .env.example
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── response.py
│   │   ├── schemas/
│   │   │   └── agent_schema.py
│   │   ├── agent/
│   │   │   ├── controller.py
│   │   │   ├── prompt_builder.py
│   │   │   ├── llm_client.py
│   │   │   ├── parser.py
│   │   │   ├── memory.py
│   │   │   └── types.py
│   │   ├── tools/
│   │   │   ├── base.py
│   │   │   ├── weather_tool.py
│   │   │   ├── time_tool.py
│   │   │   └── registry.py
│   │   └── api/
│   │       ├── agent_api.py
│   │       └── config_api.py
│   └── README.md
│
└── frontend/
    ├── package.json
    ├── index.html
    └── src/
        ├── main.ts
        ├── App.vue
        ├── api/
        │   └── agent.ts
        └── components/
            ├── AgentConsole.vue
            ├── ReactTrace.vue
            └── ApiKeyConfig.vue
```

---

# 4. 核心模块说明

## 4.1 Agent Controller

位置：

```text
backend/app/agent/controller.py
```

职责：

```text
1. 接收用户输入
2. 调用 PromptBuilder 构建 Prompt
3. 调用 LLM
4. 使用 Parser 解析 LLM 输出
5. 判断是否调用 Tool
6. 执行 Tool
7. 将 Observation 写入 Memory
8. 决定是否继续循环
9. 返回最终答案和 ReAct 轨迹
```

伪代码：

```python
for step in range(max_steps):
    prompt = prompt_builder.build(user_input, memory, tools)
    llm_output = llm_client.chat(prompt)
    parsed = parser.parse(llm_output)

    if parsed.type == "final":
        return final_answer

    if parsed.type == "action":
        observation = tool_executor.run(parsed.tool_name, parsed.tool_args)
        memory.add_observation(observation)

return "超过最大推理轮数"
```

---

# 5. ReAct 输出格式设计

为了方便 Parser 稳定解析，要求 LLM 每次必须输出 JSON。

## 5.1 调用工具格式

```json
{
  "thought": "用户想知道东京天气，我需要调用天气工具。",
  "action": "get_weather",
  "action_input": {
    "city": "Tokyo"
  }
}
```

## 5.2 最终回答格式

```json
{
  "thought": "我已经拿到了天气数据，可以回答用户。",
  "final_answer": "东京今天多云，气温约 18°C。"
}
```

---

# 6. Tool 设计

## 6.1 Tool 基类

```python
class BaseTool:
    name: str
    description: str

    async def run(self, **kwargs) -> str:
        raise NotImplementedError
```

---

## 6.2 工具注册表

```python
TOOLS = {
    "get_weather": WeatherTool(),
    "get_current_time": TimeTool(),
}
```

---

## 6.3 天气工具

位置：

```text
backend/app/tools/weather_tool.py
```

职责：

```text
根据 city 调用真实天气 API。
API Key 从 .env 读取。
```

.env：

```env
WEATHER_API_KEY=你的天气APIKEY
WEATHER_API_BASE_URL=https://api.openweathermap.org/data/2.5/weather
```

接口逻辑：

```python
params = {
    "q": city,
    "appid": settings.WEATHER_API_KEY,
    "units": "metric",
    "lang": "zh_cn"
}
```

---

# 7. API 设计

## 7.1 Agent 对话接口

```http
POST /api/agent/chat
```

请求：

```json
{
  "session_id": "demo-session",
  "message": "帮我看看东京今天天气怎么样"
}
```

响应：

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "answer": "东京今天多云，气温约 18°C。",
    "trace": [
      {
        "step": 1,
        "thought": "用户询问东京天气，需要调用天气工具。",
        "action": "get_weather",
        "action_input": {
          "city": "Tokyo"
        },
        "observation": "东京天气：多云，18°C"
      },
      {
        "step": 2,
        "thought": "我已经获得天气信息，可以回答用户。",
        "final_answer": "东京今天多云，气温约 18°C。"
      }
    ]
  }
}
```

---

## 7.2 API Key 配置查看接口

```http
GET /api/config
```

响应：

```json
{
  "llm_configured": true,
  "weather_configured": true
}
```

---

# 8. 前端页面设计

## 8.1 页面目标

前端不是普通聊天框，而是要把 ReAct 过程可视化出来。

页面分三块：

```text
┌────────────────────────────┐
│ API Key 配置状态             │
├────────────────────────────┤
│ 用户输入区 + 发送按钮         │
├────────────────────────────┤
│ ReAct 推理轨迹可视化          │
├────────────────────────────┤
│ 最终回答                     │
└────────────────────────────┘
```

---

## 8.2 ReAct 可视化卡片

每一轮显示：

```text
Step 1

Thought:
用户问天气，需要调用天气工具。

Action:
get_weather

Action Input:
{
  "city": "Tokyo"
}

Observation:
东京天气：多云，18°C
```

最后一轮显示：

```text
Final Answer:
东京今天多云，气温约 18°C。
```

---

# 9. 后端核心代码骨架

## 9.1 pyproject.toml

```toml
[tool.poetry]
name = "react-agent-demo"
version = "0.1.0"
description = "A simple FastAPI ReAct Agent demo"
authors = ["your-name"]
package-mode = false

[tool.poetry.dependencies]
python = "^3.11"
fastapi = "^0.115.0"
uvicorn = {extras = ["standard"], version = "^0.30.0"}
pydantic = "^2.8.0"
pydantic-settings = "^2.4.0"
httpx = "^0.27.0"
python-dotenv = "^1.0.1"

[tool.poetry.group.dev.dependencies]
pytest = "^8.0.0"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

---

## 9.2 .env.example

```env
LLM_API_KEY=
LLM_API_BASE_URL=
LLM_MODEL=

WEATHER_API_KEY=
WEATHER_API_BASE_URL=https://api.openweathermap.org/data/2.5/weather
```

---

## 9.3 config.py

```python
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    LLM_API_KEY: str | None = None
    LLM_API_BASE_URL: str | None = None
    LLM_MODEL: str = "gpt-4o-mini"

    WEATHER_API_KEY: str | None = None
    WEATHER_API_BASE_URL: str = "https://api.openweathermap.org/data/2.5/weather"

    class Config:
        env_file = ".env"


settings = Settings()
```

---

## 9.4 Agent 请求模型

```python
from pydantic import BaseModel


class AgentChatRequest(BaseModel):
    session_id: str = "default"
    message: str


class AgentChatResponse(BaseModel):
    answer: str
    trace: list[dict]
```

---

## 9.5 PromptBuilder

```python
class PromptBuilder:
    def build(self, user_message: str, memory: list[dict], tools_desc: str) -> str:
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
```

---

## 9.6 Parser

```python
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
```

---

## 9.7 WeatherTool

```python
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
```

---

## 9.8 TimeTool

```python
from datetime import datetime


class TimeTool:
    name = "get_current_time"
    description = "获取当前服务器时间"

    async def run(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
```

---

## 9.9 Tool Registry

```python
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
```

---

## 9.10 Memory

```python
class MemoryStore:
    def __init__(self):
        self.sessions: dict[str, list[dict]] = {}

    def get(self, session_id: str) -> list[dict]:
        return self.sessions.setdefault(session_id, [])

    def add(self, session_id: str, item: dict):
        self.sessions.setdefault(session_id, []).append(item)


memory_store = MemoryStore()
```

---

## 9.11 Agent Controller

```python
from app.agent.prompt_builder import PromptBuilder
from app.agent.parser import ReactParser
from app.agent.memory import memory_store
from app.tools.registry import tool_registry, get_tools_description


class AgentController:
    def __init__(self, llm_client):
        self.llm_client = llm_client
        self.prompt_builder = PromptBuilder()
        self.parser = ReactParser()
        self.max_steps = 5

    async def run(self, session_id: str, user_message: str) -> dict:
        trace = []

        for step in range(1, self.max_steps + 1):
            memory = memory_store.get(session_id)
            tools_desc = get_tools_description()

            prompt = self.prompt_builder.build(
                user_message=user_message,
                memory=memory,
                tools_desc=tools_desc,
            )

            llm_text = await self.llm_client.chat(prompt)
            parsed = self.parser.parse(llm_text)

            if parsed["type"] == "final":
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
                tool_name = parsed["action"]
                tool_input = parsed.get("action_input", {})

                tool = tool_registry.get(tool_name)

                if not tool:
                    observation = f"工具 {tool_name} 不存在。"
                else:
                    observation = await tool.run(**tool_input)

                item = {
                    "step": step,
                    "thought": parsed.get("thought"),
                    "action": tool_name,
                    "action_input": tool_input,
                    "observation": observation,
                }

                trace.append(item)
                memory_store.add(session_id, item)

        return {
            "answer": "Agent 已达到最大推理轮数，自动停止。",
            "trace": trace,
        }
```

---

# 10. 前端核心设计

## 10.1 AgentConsole.vue

核心功能：

```text
1. 输入用户问题
2. 点击发送
3. 请求 /api/agent/chat
4. 显示最终回答
5. 渲染 trace
```

页面结构：

```vue
<template>
  <div class="page">
    <ApiKeyConfig />

    <el-card>
      <el-input
        v-model="message"
        type="textarea"
        placeholder="请输入问题，例如：东京今天天气怎么样？"
      />
      <el-button type="primary" @click="sendMessage">
        发送
      </el-button>
    </el-card>

    <ReactTrace :trace="trace" />

    <el-card v-if="answer">
      <h3>最终回答</h3>
      <p>{{ answer }}</p>
    </el-card>
  </div>
</template>
```

---

## 10.2 ReactTrace.vue

```vue
<template>
  <el-card>
    <h3>ReAct 推理轨迹</h3>

    <el-timeline>
      <el-timeline-item
        v-for="item in trace"
        :key="item.step"
        :timestamp="'Step ' + item.step"
      >
        <div>
          <p><strong>Thought：</strong>{{ item.thought }}</p>

          <template v-if="item.action">
            <p><strong>Action：</strong>{{ item.action }}</p>
            <pre>{{ item.action_input }}</pre>
            <p><strong>Observation：</strong>{{ item.observation }}</p>
          </template>

          <template v-if="item.final_answer">
            <p><strong>Final Answer：</strong>{{ item.final_answer }}</p>
          </template>
        </div>
      </el-timeline-item>
    </el-timeline>
  </el-card>
</template>
```

---

# 11. 启动方式

## 11.1 后端

```bash
cd backend
poetry install
poetry shell
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

---

## 11.2 前端

```bash
cd frontend
npm install
npm run dev
```

---

# 12. 这个 Demo 要体现的核心能力

最终页面必须能看到：

```text
用户问：
东京天气怎么样？

Step 1:
Thought：用户询问天气，需要调用天气工具
Action：get_weather
Action Input：{"city": "Tokyo"}
Observation：Tokyo 当前天气：多云，温度 18°C

Step 2:
Thought：我已经获得天气结果，可以回答用户
Final Answer：东京当前天气多云，约 18°C。
```

---

# 13. 第一版不做什么

为了保持简单，第一版不做：

```text
不做用户登录
不做数据库
不做复杂权限
不做多 Agent
不做 LangChain
不做 LangGraph
不做复杂工作流编排
不做真正长期记忆
```

---

# 14. 后续可升级方向

```text
1. MemoryStore 从内存升级到 Redis
2. Tool 调用日志落 PostgreSQL
3. 支持前端动态新增 Tool
4. 接入 LangChain / LangGraph
5. 加入风险分流 Tool
6. 加入最大 Token 控制
7. 加入 Observation 压缩
8. 加入失败重试机制
9. 加入工具调用白名单
10. 加入 Agent 执行中断按钮
```

---

# 15. 最终定位

这个项目不是为了做聊天机器人。

它的定位是：

```text
一个用于学习和展示 ReAct Agent 核心机制的 FastAPI + Vue 可视化 Demo
```

一句话：

```text
LLM 负责思考，Parser 负责翻译，Tools 负责执行，Controller 负责循环。
```
