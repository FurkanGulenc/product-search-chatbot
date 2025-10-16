from langchain_openai import ChatOpenAI
from app.config import OPENAI_API_KEY, OPENAI_MODEL
from app.llm.tools import get_product_by_product_id, search_product_by_name, update_product_field, find_similar_product_name

llm = ChatOpenAI(
    openai_api_key=OPENAI_API_KEY,
    model=OPENAI_MODEL,
    temperature=0
)

tools = [get_product_by_product_id, search_product_by_name, update_product_field, find_similar_product_name]
llm_with_tools = llm.bind_tools(tools)