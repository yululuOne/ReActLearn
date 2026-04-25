# ReAct Agent Demo Backend

## 启动

```bash
cd backend
poetry install
cp .env.example .env
# 编辑 .env 填入 API Key
poetry shell
uvicorn app.main:app --reload --port 8000
```

## API

- `POST /api/agent/chat` - 对话接口
- `GET /api/config` - 配置状态