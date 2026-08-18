"""Abstraction around the LLM provider so the app never depends on one
vendor directly. If no API key is configured, callers should fall back
to the deterministic (template-based) narrative generation used
throughout ai/insight_engine.py and ai/recommendations.py — the app's
core "no hallucination" numbers never depend on this class.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from core.configuration import ANTHROPIC_API_KEY, OPENAI_API_KEY


class AIProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, context: str = "") -> str:
        ...

    @property
    @abstractmethod
    def available(self) -> bool:
        ...


class AnthropicProvider(AIProvider):
    def __init__(self, api_key: str = ANTHROPIC_API_KEY, model: str = "claude-sonnet-4-6"):
        self.api_key = api_key
        self.model = model

    @property
    def available(self) -> bool:
        return bool(self.api_key)

    def generate(self, prompt: str, context: str = "") -> str:
        if not self.available:
            raise RuntimeError("Anthropic API key not configured.")
        import anthropic
        client = anthropic.Anthropic(api_key=self.api_key)
        full_prompt = f"{context}\n\n{prompt}" if context else prompt
        response = client.messages.create(
            model=self.model,
            max_tokens=1000,
            messages=[{"role": "user", "content": full_prompt}],
        )
        return "".join(block.text for block in response.content if hasattr(block, "text"))


class NullProvider(AIProvider):
    """Used when no AI provider is configured — deterministic engines handle everything."""

    @property
    def available(self) -> bool:
        return False

    def generate(self, prompt: str, context: str = "") -> str:
        raise RuntimeError("No AI provider configured. Set ANTHROPIC_API_KEY or OPENAI_API_KEY.")


def get_ai_provider() -> AIProvider:
    if ANTHROPIC_API_KEY:
        return AnthropicProvider()
    return NullProvider()
