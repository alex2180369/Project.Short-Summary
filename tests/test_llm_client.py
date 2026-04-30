"""Tests for llm_client module."""

from __future__ import annotations

from types import SimpleNamespace

import pytest  # type: ignore[reportMissingImports]

from src import llm_client
from src.llm_client import LLMClient


class _FakeCompletions:
    def __init__(self) -> None:
        self.last_kwargs: dict[str, object] = {}
        self.content: str = "ok"

    def create(self, **kwargs: object) -> SimpleNamespace:
        self.last_kwargs = kwargs
        message = SimpleNamespace(content=self.content)
        choice = SimpleNamespace(message=message)
        return SimpleNamespace(choices=[choice])


class _FakeOpenAI:
    def __init__(self, **_: object) -> None:
        self.chat = SimpleNamespace(completions=_FakeCompletions())


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch) -> LLMClient:
    monkeypatch.setattr(llm_client, "OpenAI", _FakeOpenAI)
    return LLMClient(
        base_url="https://proxy.example.com/v1",
        api_key="test-key",
        model="gpt-4o-mini",
    )


def test_init_uses_env_base_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BASE_URL", "https://env-proxy.example.com/v1")
    monkeypatch.setenv("OPENAI_API_KEY", "env-key")
    monkeypatch.setattr(llm_client, "OpenAI", _FakeOpenAI)

    created = LLMClient(base_url=None)

    assert created.base_url == "https://env-proxy.example.com/v1"
    assert created.api_key == "env-key"


def test_chat_returns_text(client: LLMClient) -> None:
    fake_completions = client._client.chat.completions
    fake_completions.content = "  hello world  "

    result = client.chat("Say hello")

    assert result == "hello world"
    assert fake_completions.last_kwargs["messages"][0]["role"] == "system"
    assert fake_completions.last_kwargs["messages"][1]["content"] == "Say hello"


def test_chat_with_system_uses_given_prompt(client: LLMClient) -> None:
    fake_completions = client._client.chat.completions
    fake_completions.content = "answer"

    result = client.chat_with_system("You are strict.", "Question")

    assert result == "answer"
    assert fake_completions.last_kwargs["messages"][0]["content"] == "You are strict."


def test_chat_json_parses_dictionary(client: LLMClient) -> None:
    fake_completions = client._client.chat.completions
    fake_completions.content = '{"summary":"short"}'

    result = client.chat_json("Return JSON.", "Summarize text")

    assert result == {"summary": "short"}
    assert fake_completions.last_kwargs["response_format"] == {"type": "json_object"}


def test_dynamic_settings_update(client: LLMClient) -> None:
    client.set_system_prompt("You are concise.")
    client.set_max_tokens(128)
    fake_completions = client._client.chat.completions
    fake_completions.content = "done"

    _ = client.chat("test")

    assert fake_completions.last_kwargs["max_tokens"] == 128
    assert fake_completions.last_kwargs["messages"][0]["content"] == "You are concise."
