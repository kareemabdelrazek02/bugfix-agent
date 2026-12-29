import asyncio

import pytest
from langchain_core.exceptions import (
    ModelAPIError,
    ModelAuthenticationError,
    ModelRateLimitError,
)
from langchain_core.messages import AIMessage

from bugfix_agent.llm import ask_llm, create_llm


class FakeLLM:
    """Raises or returns the given replies, one per request."""

    def __init__(self, *replies):
        self.replies = list(replies)

    async def ainvoke(self, messages):
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def test_retries_after_temporary_errors():
    llm = FakeLLM(ModelRateLimitError(), ModelAPIError(), AIMessage("Hello"))

    assert asyncio.run(ask_llm(llm, [], retry_waits=(0, 0, 0))).text == "Hello"


def test_waits_longer_before_each_retry(monkeypatch):
    waits = []

    async def fake_sleep(seconds):
        waits.append(seconds)

    monkeypatch.setattr("bugfix_agent.llm.asyncio.sleep", fake_sleep)
    llm = FakeLLM(*[ModelRateLimitError()] * 3, AIMessage("Hello"))

    asyncio.run(ask_llm(llm, []))

    assert waits == [15, 30, 60]


def test_gives_up_after_the_last_retry():
    llm = FakeLLM(*[ModelRateLimitError()] * 5)

    with pytest.raises(ModelRateLimitError):
        asyncio.run(ask_llm(llm, [], retry_waits=(0, 0, 0)))

    assert len(llm.replies) == 1  # Four of the five replies were used.


def test_does_not_retry_a_wrong_key():
    llm = FakeLLM(ModelAuthenticationError(), AIMessage("Hello"))

    with pytest.raises(ModelAuthenticationError):
        asyncio.run(ask_llm(llm, [], retry_waits=(0, 0, 0)))

    assert len(llm.replies) == 1


def test_creates_the_default_model(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "not-a-real-key")

    assert "gemini-3.8-flash" in create_llm().model
