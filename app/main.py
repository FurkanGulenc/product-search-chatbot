from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import redis

from app.chain import chat_app
from app.llm.history import get_history

from app.llm.tools import (get_product_by_product_id, search_product_by_name,find_similar_product_name,update_product_field)

from langchain_core.messages import AIMessage, ToolMessage
from app.config import REDIS_URL
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from fastapi import Request

# FastAPI uygulaması
app = FastAPI()

# CORS ayarları
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db 
from sqlalchemy.future import select
from app.db.models import Company
from functools import partial


# Redis bağlantısı
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_homepage():
    return FileResponse("static/html/index.html")

tool_registry = {
    "get_product_by_product_id": get_product_by_product_id,
    "update_product_field": update_product_field,
    "search_product_by_name": search_product_by_name,
    "find_similar_product_name": find_similar_product_name
}

# Pydantic model
class ChatRequest(BaseModel):
    input: str
    session_id: str = "anonymous"


@app.post("/login")
async def login(payload: dict, db: AsyncSession = Depends(get_db)):
    username = payload.get("username")
    if not username:
        raise HTTPException(status_code=400, detail="username zorunludur")

    result = await db.execute(select(Company).where(Company.name == username))
    user = result.scalar_one_or_none()

    company_name = user.name
    company_id = user.id

    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")

    keys = redis_client.keys(f"message_store:{username}:*")
    session_ids = sorted(set(k.split(":")[2] for k in keys if len(k.split(":")) == 3))

    return {
        "username": username,
        "company_id": company_id,
        "company_name": company_name, 
        "sessions": session_ids
    }


@app.get("/sessions/{username}")
def list_user_sessions(username: str):
    keys = redis_client.keys(f"message_store:{username}:*")
    session_ids = sorted(
        set(
            k.split(":")[2]
            for k in keys
            if len(k.split(":")) == 3 and k.split(":")[2]
        )
    )
    return {"username": username, "sessions": session_ids}

@app.get("/sessions/{username}/{session_id}")
def get_session_messages(username: str, session_id: str):
    session_key = f"{username}:{session_id}"
    history = get_history(session_key)
    return {"messages": [m.dict() for m in history.messages]}


@app.post("/chat")
async def chat_endpoint(request: Request):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Geçersiz JSON formatı")

    user_input = data.get("input")
    username = data.get("username")
    session_id = data.get("session_id", "anonymous")
    company_id = data.get("company_id")

    if not user_input:
        raise HTTPException(status_code=422, detail="'input' alanı zorunludur")

    session_key = f"{username}:{session_id}"
    print(f"Giden session_key: {session_key}")

    # Başlangıç mesajı
    response = await chat_app.ainvoke(
        {
            "input": user_input,
            "company_name": username,
            "company_id": company_id
        },
        config={"configurable": {"session_id": session_key}}
    )
    print("Model yanıtı 1:", response)

    # Tool varsa zincir devam etsin
    final_tool_result = None
    current_tool_name = None

    # Tool varsa zincir devam etsin
    while isinstance(response, AIMessage) and response.tool_calls:
        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            current_tool_name = tool_name  # ❗ hangisi çağrıldı kaydet
            tool_fn = tool_registry.get(tool_name)

            if tool_fn:
                try:
                    result = await tool_fn.ainvoke(tool_args)
                    final_tool_result = result  # ❗ sonucu sakla
                    print(f"✅ Tool sonucu ({tool_name}): {result}")
                    tool_message = ToolMessage(
                        content=result[0] if isinstance(result, tuple) else str(result),
                        tool_call_id=tool_call["id"]
                    )
                except Exception as e:
                    tool_message = ToolMessage(
                        content=f"Hata: {str(e)}",
                        tool_call_id=tool_call["id"]
                    )
            else:
                tool_message = ToolMessage(
                    content=f"Hata: '{tool_name}' isimli tool bulunamadı.",
                    tool_call_id=tool_call["id"]
                )

            get_history(session_key).add_message(tool_message)

        response = await chat_app.ainvoke(
            {
                "input": "",
                "company_name": username,
                "company_id": company_id
            },
            config={"configurable": {"session_id": session_key}}
        )

        print("Model yanıtı sonraki adım:", response)

    # ✅ Eğer tool find_similar_product_name ise tool_data döndür
    if current_tool_name == "find_similar_product_name" and isinstance(final_tool_result, list):
        return {
            "response": response.content,
            "tool_data": final_tool_result
        }

    return {"response": response.content}
