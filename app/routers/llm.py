"""LLM API routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.llm_client import LLMClient

router = APIRouter()
client = LLMClient(base_url=None, api_key=None)


class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=1)


class ChatWithSystemRequest(BaseModel):
    system_prompt: str = Field(..., min_length=1)
    user_prompt: str = Field(..., min_length=1)


class ChatJSONRequest(BaseModel):
    system_prompt: str = Field(..., min_length=1)
    user_prompt: str = Field(..., min_length=1)
    jsonStandard: str = Field(..., min_length=1)


@router.post("/chat")
def chat_endpoint(payload: ChatRequest) -> dict[str, str]:
    """Вызывает метод chat."""
    try:
        return {"result": client.chat(payload.prompt)}
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


@router.post("/chat-with-system")
def chat_with_system_endpoint(payload: ChatWithSystemRequest) -> dict[str, str]:
    """Вызывает метод chat_with_system."""
    try:
        return {
            "result": client.chat_with_system(
                system_prompt=payload.system_prompt,
                user_prompt=payload.user_prompt,
            )
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


@router.post("/chat-json")
def chat_json_endpoint(payload: ChatJSONRequest) -> dict[str, Any]:
    """Вызывает метод chat_json."""
    try:
        return client.chat_json(
            system_prompt=payload.system_prompt,
            user_prompt=payload.user_prompt,
            json_standard=payload.jsonStandard,
        )
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error
