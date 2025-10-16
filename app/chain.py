from app.llm.prompt import prompt, get_product_prompt, update_product_prompt, search_web_prompt, find_similar_prompt
from app.llm.memory import get_memory
from app.llm.history import get_history
from app.llm.model import llm_with_tools
from langchain_core.runnables.history import RunnableWithMessageHistory

chain = prompt | llm_with_tools

chat_app = RunnableWithMessageHistory(
    runnable=chain,
    get_session_history=get_history,
    get_memory=get_memory,
    input_messages_key="input"
)

tool_runnables = {
    "get_product_by_product_id": RunnableWithMessageHistory(
        runnable=get_product_prompt | llm_with_tools,
        get_session_history=get_history,
        get_memory=get_memory,
        input_messages_key="input"
    ),
    "update_product_field": RunnableWithMessageHistory(
        runnable=update_product_prompt | llm_with_tools,
        get_session_history=get_history,
        get_memory=get_memory,
        input_messages_key="input"
    ),
    "search_product_by_name": RunnableWithMessageHistory(
        runnable=search_web_prompt | llm_with_tools,
        get_session_history=get_history,
        get_memory=get_memory,
        input_messages_key="input"
    ),
    "find_similar_product_name": RunnableWithMessageHistory(
        runnable=find_similar_prompt | llm_with_tools,
        get_session_history=get_history,
        get_memory=get_memory,
        input_messages_key="input"
    )
}