import os
from functools import lru_cache

@lru_cache
def get_llm(model: str | None = None, temperature: float = 0.3):
    """Single point of control for which model backs the system.
    Swap providers here without touching any node."""
    model = model or os.environ.get("AI_MODEL", "claude-sonnet-4-6")

    if model.startswith("claude"):
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=model, temperature=temperature)
    else:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model, temperature=temperature)
