from abc import ABC, abstractmethod


class BaseTool(ABC):
    name: str
    description: str

    async def run(self, **kwargs) -> str:
        raise NotImplementedError