"""from fastapi import FastAPI
from langserve import add_routes
from app.chain import chat_app

app = FastAPI()

add_routes(
    app,
    chat_app,
    path="/chat",  # Senin zincirin burada "/chat" altında sunulacak
)
"""