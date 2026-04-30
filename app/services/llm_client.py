"""Клиент для взаимодействия с LLM через Proxy API."""

from __future__ import annotations

import json
import os
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI


def _load_base_url_from_env() -> str:
    """Загружает BASE_URL из переменных окружения."""
    load_dotenv()
    base_url = os.environ.get("BASE_URL")
    if not base_url:
        raise ValueError("Переменная BASE_URL не задана в окружении.")
    return base_url


def _load_api_key_from_env() -> str:
    """Загружает OPENAI_API_KEY из переменных окружения."""
    load_dotenv()
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Переменная OPENAI_API_KEY не задана в окружении.")
    return api_key


class LLMClient:
    """Высокоуровневый клиент для текстовых и JSON-ответов от LLM."""

    def __init__(
        self,
        base_url: str | None,
        api_key: str | None = None,
        model: str = "gpt-4o-mini",
        system_prompt: str = "You are a helpful assistant.",
        max_tokens: int = 512,
    ) -> None:
        resolved_base_url = base_url or _load_base_url_from_env()
        resolved_api_key = api_key or _load_api_key_from_env()
        self.base_url = resolved_base_url
        self.api_key = resolved_api_key
        self.model = model
        self.system_prompt = system_prompt
        self.max_tokens = max_tokens
        self._client = OpenAI(
            base_url=resolved_base_url,
            api_key=resolved_api_key,
            default_headers={"Authorization": f"Bearer {resolved_api_key}"},
        )

    def set_system_prompt(self, system_prompt: str) -> None:
        """Обновляет системный промпт по умолчанию."""
        self.system_prompt = system_prompt

    def set_max_tokens(self, max_tokens: int) -> None:
        """Обновляет лимит токенов для запросов."""
        self.max_tokens = max_tokens

    def chat(self, prompt: str) -> str:
        """Отправляет простой запрос и возвращает текстовый ответ."""
        content = self._create_completion(
            system_prompt=self.system_prompt,
            user_prompt=prompt,
        )
        return content.strip()

    def chat_with_system(self, system_prompt: str, user_prompt: str) -> str:
        """Отправляет запрос с кастомным системным промптом."""
        content = self._create_completion(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )
        return content.strip()

    def chat_json(
        self,
        system_prompt: str,
        user_prompt: str,
        json_standard: str,
    ) -> dict[str, Any]:
        """Отправляет запрос и парсит структурированный JSON-ответ."""
        content = self._create_completion(
            system_prompt=f"{system_prompt}\nJSON-стандарт: {json_standard}",
            user_prompt=user_prompt,
            response_format={"type": "json_object"},
        )
        normalized_content = self._strip_markdown_fence(content)
        data: Any = json.loads(normalized_content)
        if not isinstance(data, dict):
            raise ValueError("JSON-ответ от LLM не является объектом.")
        return data

    def _create_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        response_format: dict[str, str] | None = None,
    ) -> str:
        """Создает completion с общими параметрами запроса."""
        request_payload: dict[str, Any] = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        if response_format:
            request_payload["response_format"] = response_format

        response = self._client.chat.completions.create(**request_payload)
        content = response.choices[0].message.content
        if content is None:
            raise ValueError("LLM вернула пустой ответ.")
        return content

    @staticmethod
    def _strip_markdown_fence(content: str) -> str:
        """Удаляет markdown-обрамление JSON, если оно присутствует."""
        text = content.strip()
        if text.startswith("```json"):
            text = text.removeprefix("```json").strip()
        if text.startswith("```"):
            text = text.removeprefix("```").strip()
        if text.endswith("```"):
            text = text[:-3].strip()
        return text
