"""
FastAPI backend - exposes the agent as a /chat endpoint for the Streamlit frontend.

Run with: uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config import CORS_ORIGINS
from agent import get_agent_executor
from guardrails import input_guardrail, redact_pii

app = FastAPI(title="UET University Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    is_safe, message = input_guardrail(req.message)
    if not is_safe:
        return ChatResponse(reply=message)

    cleaned_message = redact_pii(req.message)
    executor = get_agent_executor(req.session_id)
    result = executor.invoke({"input": cleaned_message})
    return ChatResponse(reply=result["output"])
