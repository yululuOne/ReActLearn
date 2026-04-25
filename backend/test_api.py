import sys
sys.stdout = sys.stderr
print('START', flush=True)
import httpx
print('httpx imported', flush=True)
from app.core.config import settings
print(f'key={settings.DEEPSEEK_API_KEY[:5]}', flush=True)

import asyncio

async def test():
    print('testing', flush=True)
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(
            f'{settings.DEEPSEEK_API_BASE_URL}/chat/completions',
            headers={
                'Authorization': f'Bearer {settings.DEEPSEEK_API_KEY}',
                'Content-Type': 'application/json',
            },
            json={
                'model': settings.DEEPSEEK_MODEL,
                'messages': [{'role': 'user', 'content': 'say hello'}],
            },
        )
        print(f'Status: {resp.status_code}', flush=True)
        print(resp.json(), flush=True)

asyncio.run(test())