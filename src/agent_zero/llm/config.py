import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict


@dataclass(frozen=True)
class LLMConfig:
    base_url: str
    api_key: str
    model: str


def load_dotenv(path: str = ".env") -> Dict[str, str]:
    env_path = Path(path)
    values: Dict[str, str] = {}

    if not env_path.exists():
        return values

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")

        values[key] = value
        os.environ.setdefault(key, value)

    return values


def load_llm_config(env_path: str = ".env") -> LLMConfig:
    load_dotenv(env_path)

    return LLMConfig(
        base_url=os.getenv("OPENAI_BASE_URL", "").rstrip("/"),
        api_key=os.getenv("OPENAI_API_KEY", ""),
        model=os.getenv("OPENAI_MODEL", ""),
    )