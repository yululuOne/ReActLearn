class MemoryStore:
    def __init__(self):
        self.sessions: dict[str, list[dict]] = {}

    def get(self, session_id: str) -> list[dict]:
        return self.sessions.setdefault(session_id, [])

    def add(self, session_id: str, item: dict):
        self.sessions.setdefault(session_id, []).append(item)


memory_store = MemoryStore()