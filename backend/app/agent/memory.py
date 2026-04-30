class MemoryStore:
    def __init__(self):
        # 每个 session 都维护自己的一组 ReAct 历史步骤。
        self.sessions: dict[str, list[dict]] = {}

    def get(self, session_id: str) -> list[dict]:
        # 返回已有历史；如果是新会话，就顺手初始化一个空列表。
        return self.sessions.setdefault(session_id, [])

    def add(self, session_id: str, item: dict):
        # 追加最新的 action/observation，供后续 prompt 继续完成闭环。
        self.sessions.setdefault(session_id, []).append(item)


# 这是一个进程内共享的简单存储，对当前这个 demo 已经足够。
memory_store = MemoryStore()