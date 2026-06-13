"""
LLM Client Wrapper
==================
Unified client for multiple LLM providers with built-in
retry logic, latency tracking, and response normalization.

Author: Senior SDET — AI Quality Engineering
"""

from __future__ import annotations

import time
import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional

from loguru import logger
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)


class LLMProvider(str, Enum):
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    AZURE = "azure"
    OLLAMA = "ollama"


@dataclass
class LLMResponse:
    """Normalised response object returned by all provider clients."""

    content: str
    model: str
    provider: LLMProvider
    latency_ms: float
    input_tokens: int
    output_tokens: int
    finish_reason: str
    raw_response: Any = field(default=None, repr=False)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    @property
    def is_complete(self) -> bool:
        return self.finish_reason in {"end_turn", "stop", "length"}


@dataclass
class LLMRequest:
    """Input structure for LLM calls — provider-agnostic."""

    prompt: str
    system_prompt: Optional[str] = None
    max_tokens: int = 1024
    temperature: float = 0.0
    top_p: float = 1.0
    timeout_seconds: float = 30.0
    metadata: dict = field(default_factory=dict)


class BaseLLMClient(ABC):
    """Abstract base class for all LLM provider clients."""

    def __init__(self, model: str, api_key: str):
        self.model = model
        self.api_key = api_key
        self._call_count = 0
        self._total_latency_ms = 0.0

    @abstractmethod
    def complete(self, request: LLMRequest) -> LLMResponse:
        """Synchronous completion call."""
        ...

    @abstractmethod
    async def acomplete(self, request: LLMRequest) -> LLMResponse:
        """Asynchronous completion call."""
        ...

    @property
    def average_latency_ms(self) -> float:
        if self._call_count == 0:
            return 0.0
        return self._total_latency_ms / self._call_count

    def _track(self, latency_ms: float) -> None:
        self._call_count += 1
        self._total_latency_ms += latency_ms


class AnthropicClient(BaseLLMClient):
    """
    Anthropic Claude client with retry logic and latency tracking.

    Usage:
        client = AnthropicClient(model="claude-sonnet-4-6", api_key="sk-...")
        response = client.complete(LLMRequest(prompt="Hello world"))
    """

    def __init__(self, model: str = "claude-sonnet-4-6", api_key: str = ""):
        super().__init__(model, api_key)
        try:
            import anthropic
            self._client = anthropic.Anthropic(api_key=api_key)
            self._async_client = anthropic.AsyncAnthropic(api_key=api_key)
        except ImportError:
            raise RuntimeError("anthropic package not installed. Run: pip install anthropic")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    def complete(self, request: LLMRequest) -> LLMResponse:
        logger.debug(f"[Anthropic] Calling {self.model} | temp={request.temperature}")
        t0 = time.perf_counter()

        kwargs: dict[str, Any] = {
            "model": self.model,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "messages": [{"role": "user", "content": request.prompt}],
        }
        if request.system_prompt:
            kwargs["system"] = request.system_prompt

        raw = self._client.messages.create(**kwargs)
        latency_ms = (time.perf_counter() - t0) * 1000
        self._track(latency_ms)

        response = LLMResponse(
            content=raw.content[0].text,
            model=raw.model,
            provider=LLMProvider.ANTHROPIC,
            latency_ms=latency_ms,
            input_tokens=raw.usage.input_tokens,
            output_tokens=raw.usage.output_tokens,
            finish_reason=raw.stop_reason or "end_turn",
            raw_response=raw,
        )
        logger.info(
            f"[Anthropic] ✓ {latency_ms:.0f}ms | "
            f"{response.total_tokens} tokens | {response.finish_reason}"
        )
        return response

    async def acomplete(self, request: LLMRequest) -> LLMResponse:
        logger.debug(f"[Anthropic] Async calling {self.model}")
        t0 = time.perf_counter()

        kwargs: dict[str, Any] = {
            "model": self.model,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "messages": [{"role": "user", "content": request.prompt}],
        }
        if request.system_prompt:
            kwargs["system"] = request.system_prompt

        raw = await self._async_client.messages.create(**kwargs)
        latency_ms = (time.perf_counter() - t0) * 1000
        self._track(latency_ms)

        return LLMResponse(
            content=raw.content[0].text,
            model=raw.model,
            provider=LLMProvider.ANTHROPIC,
            latency_ms=latency_ms,
            input_tokens=raw.usage.input_tokens,
            output_tokens=raw.usage.output_tokens,
            finish_reason=raw.stop_reason or "end_turn",
            raw_response=raw,
        )


class OpenAIClient(BaseLLMClient):
    """OpenAI GPT client with retry and latency tracking."""

    def __init__(self, model: str = "gpt-4o", api_key: str = ""):
        super().__init__(model, api_key)
        try:
            import openai
            self._client = openai.OpenAI(api_key=api_key)
            self._async_client = openai.AsyncOpenAI(api_key=api_key)
        except ImportError:
            raise RuntimeError("openai package not installed. Run: pip install openai")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10), reraise=True)
    def complete(self, request: LLMRequest) -> LLMResponse:
        t0 = time.perf_counter()
        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.prompt})

        raw = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        )
        latency_ms = (time.perf_counter() - t0) * 1000
        self._track(latency_ms)

        choice = raw.choices[0]
        return LLMResponse(
            content=choice.message.content or "",
            model=raw.model,
            provider=LLMProvider.OPENAI,
            latency_ms=latency_ms,
            input_tokens=raw.usage.prompt_tokens,
            output_tokens=raw.usage.completion_tokens,
            finish_reason=choice.finish_reason or "stop",
            raw_response=raw,
        )

    async def acomplete(self, request: LLMRequest) -> LLMResponse:
        t0 = time.perf_counter()
        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.prompt})

        raw = await self._async_client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        )
        latency_ms = (time.perf_counter() - t0) * 1000
        self._track(latency_ms)
        choice = raw.choices[0]
        return LLMResponse(
            content=choice.message.content or "",
            model=raw.model,
            provider=LLMProvider.OPENAI,
            latency_ms=latency_ms,
            input_tokens=raw.usage.prompt_tokens,
            output_tokens=raw.usage.completion_tokens,
            finish_reason=choice.finish_reason or "stop",
            raw_response=raw,
        )


def create_client(provider: str, model: str, api_key: str) -> BaseLLMClient:
    """Factory function — create the right client by provider name."""
    providers = {
        LLMProvider.ANTHROPIC: AnthropicClient,
        LLMProvider.OPENAI: OpenAIClient,
    }
    p = LLMProvider(provider.lower())
    cls = providers.get(p)
    if cls is None:
        raise ValueError(f"Unsupported provider: {provider}. Options: {list(providers)}")
    return cls(model=model, api_key=api_key)
