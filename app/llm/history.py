from langchain_community.chat_message_histories import RedisChatMessageHistory
from app.config import REDIS_URL

def get_history(session_key: str):
    return RedisChatMessageHistory(session_id=session_key, url=REDIS_URL)
