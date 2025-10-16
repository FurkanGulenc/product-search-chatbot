from langchain.memory import CombinedMemory, ConversationBufferMemory, ConversationSummaryMemory
from langchain_community.memory.kg import ConversationKGMemory
from app.llm.history import get_history
from app.llm.model import llm

def get_memory(session_key: str):
    company = session_key.split(":")[0]
    global_key = f"{company}:_global"

    session_history = get_history(session_key)
    global_kg_history = get_history(global_key)

    return CombinedMemory(
        memories=[
            ConversationBufferMemory(chat_memory=session_history, return_messages=True),  # session'a özel
            ConversationSummaryMemory(llm=llm, chat_memory=session_history),              # session'a özel
            ConversationKGMemory(llm=llm, chat_memory=global_kg_history)                  # şirket genelinde ortak
        ]
    )

