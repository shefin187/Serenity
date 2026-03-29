"""
memory_manager.py
Handles persistent per-session memory using LangChain's ConversationSummaryBufferMemory
backed by a local JSON file so memories survive server restarts.
"""

import os
import json
import datetime
from pathlib import Path
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage


MEMORY_DIR = Path("memory")
MEMORY_DIR.mkdir(exist_ok=True)

MAX_HISTORY_MESSAGES = 20  # Keep last 20 messages in active memory


def _get_memory_path(session_id: str) -> Path:
    safe_id = "".join(c for c in session_id if c.isalnum() or c in "-_")
    return MEMORY_DIR / f"{safe_id}.json"


def load_memory(session_id: str) -> list[dict]:
    """Load conversation history from disk for a given session."""
    path = _get_memory_path(session_id)
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def save_memory(session_id: str, history: list[dict]) -> None:
    """Persist conversation history to disk."""
    path = _get_memory_path(session_id)
    # Keep only the last MAX_HISTORY_MESSAGES to avoid unbounded growth
    trimmed = history[-MAX_HISTORY_MESSAGES:]
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(trimmed, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"[Memory] Could not save memory: {e}")


def append_message(session_id: str, role: str, content: str) -> None:
    """Append a single message to memory and persist immediately."""
    history = load_memory(session_id)
    history.append({
        "role": role,
        "content": content,
        "timestamp": datetime.datetime.now().isoformat()
    })
    save_memory(session_id, history)


def get_langchain_messages(session_id: str) -> list[BaseMessage]:
    """Convert stored history to LangChain message objects."""
    history = load_memory(session_id)
    messages = []
    for item in history:
        if item["role"] == "human":
            messages.append(HumanMessage(content=item["content"]))
        elif item["role"] == "ai":
            messages.append(AIMessage(content=item["content"]))
    return messages


def reset_memory(session_id: str) -> None:
    """Clear memory for a session."""
    path = _get_memory_path(session_id)
    if path.exists():
        path.unlink()


def get_memory_summary(session_id: str) -> dict:
    """Return a summary of what's stored in memory for a session."""
    history = load_memory(session_id)
    return {
        "session_id": session_id,
        "total_messages": len(history),
        "first_interaction": history[0]["timestamp"] if history else None,
        "last_interaction": history[-1]["timestamp"] if history else None,
    }


def list_sessions() -> list[str]:
    """List all session IDs that have stored memory."""
    return [p.stem for p in MEMORY_DIR.glob("*.json")]
