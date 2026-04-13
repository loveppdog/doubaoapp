from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import httpx
import json
import os

load_dotenv()

app = FastAPI(title="类豆包AI对话服务")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatMessage(BaseModel):
    message: str
    history: list[dict]

async def llm_stream(messages: list[dict]):
    api_key = os.getenv("LLM_API_KEY")
    api_url = os.getenv("LLM_API_URL", "https://api.openai.com/v1/chat/completions")
    model = os.getenv("LLM_MODEL", "gpt-3.5-turbo")

    if not api_key:
        yield "data: " + json.dumps({"error": "请配置 LLM_API_KEY"}) + "\n\n"
        return

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "temperature": 0.7,
    }

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            async with client.stream("POST", api_url, headers=headers, json=payload) as resp:
                async for line in resp.aiter_lines():
                    if line.startswith("data: "):
                        yield line + "\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"

@app.post("/api/chat")
async def chat(req: ChatMessage):
    if not req.message.strip():
        raise HTTPException(400, "消息不能为空")
    return StreamingResponse(
        llm_stream(req.history + [{"role": "user", "content": req.message}]),
        media_type="text/event-stream"
    )

@app.get("/")
def index():
    return {"msg": "AI后端服务运行成功"}