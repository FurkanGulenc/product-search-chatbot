from langchain_core.messages import BaseMessage
from app.llm.history import get_history

def print_session_history(session_key: str):
    history = get_history(session_key)
    messages: list[BaseMessage] = history.messages

    if not messages:
        print(f"📭 Session geçmişi boş: {session_key}")
        return

    print(f"🗂️ Session geçmişi ({session_key}):")
    for i, msg in enumerate(messages, 1):
        role = msg.__class__.__name__.replace("Message", "")  # e.g., AI, Human, Tool
        print(f"{i}. [{role}] {msg.content}")


print_session_history("TechNova:75a063e5")
