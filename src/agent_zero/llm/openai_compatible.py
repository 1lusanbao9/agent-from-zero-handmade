import json
from typing import List

import requests

from agent_zero.llm.base import ChatMessage
from agent_zero.llm.config import LLMConfig


class OpenAICompatibleClient:
    def __init__(self, config: LLMConfig, timeout: int = 60):
        self.config = config
        self.timeout = timeout

    def chat(self, messages: List[ChatMessage]) -> str:
        if not self.config.api_key:
            raise ValueError("OPENAI_API_KEY is empty. Please set it in .env.")

        payload = build_chat_payload(self.config.model, messages)

        try:
            response = requests.post(
                url=f"{self.config.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.config.api_key}",
                    "Content-Type": "application/json",
                },
                data=json.dumps(payload),
                timeout=self.timeout,
            )
            response.raise_for_status()
        except requests.HTTPError as error:
            detail = response.text if "response" in locals() else ""
            raise RuntimeError(
                f"LLM request failed: HTTP {error.response.status_code} {detail}"
            ) from error
        except requests.RequestException as error:
            raise RuntimeError(f"LLM request failed: {error}") from error

        result = response.json()
        return result["choices"][0]["message"]["content"]


def build_chat_payload(model: str, messages: List[ChatMessage]) -> dict:
    return {
        "model": model,
        "messages": [
            {"role": message.role, "content": message.content}
            for message in messages
        ],
    }