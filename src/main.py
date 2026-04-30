"""Application entry point."""

from __future__ import annotations

from src.config import load_settings
from src.llm_client import LLMClient


def main() -> None:
    """Run the application."""
    settings = load_settings()
    print(
        "Project scaffold is ready. "
        f"Environment: {settings.app_env}, log level: {settings.log_level}."
    )
    try:
        client = LLMClient(base_url=None, api_key=None)
        print("\n[chat]")
        print(client.chat("Напиши одно короткое приветствие."))

        print("\n[chat_with_system]")
        print(
            client.chat_with_system(
                system_prompt="Отвечай максимально кратко.",
                user_prompt="Что такое Python?",
            )
        )

        print("\n[chat_json]")
        print(
            client.chat_json(
                system_prompt=(
                    "Верни JSON-объект c полями summary и keywords. "
                    "Поле keywords должно быть списком строк."
                ),
                user_prompt="Python — язык программирования общего назначения.",
            )
        )
    except Exception as error:
        print(f"LLM demo calls failed: {error}")


if __name__ == "__main__":
    main()
