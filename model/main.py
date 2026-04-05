from fastapi import FastAPI
from pydantic import BaseModel
from chats import chat

app = FastAPI(title="Holistic Skill Intelligence API")

class ChatRequest(BaseModel):
    user_id: str
    message: str

class ChatResponse(BaseModel):
    user_id: str
    query: str
    response: str

@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest):
    reply = chat(req.user_id, req.message)
    return ChatResponse(
        user_id=req.user_id,
        query=req.message,
        response=reply
    )