# In-memory session store (replaces Redis for simplicity)
sessions = {}

def get_session(session_id: str) -> dict:
    return sessions.get(session_id, {})

def save_session(session_id: str, data: dict):
    sessions[session_id] = data

def clear_session(session_id: str):
    if session_id in sessions:
        del sessions[session_id]
