import asyncio

import httpx2
import pytest
from langchain_core.exceptions import (
    ModelAPIError,
    ModelAuthenticationError,
    ModelConnectionError,
    ModelRateLimitError,
)
from langchain_core.messages import AIMessage

from bugfix_agent.llm import ask_llm, create_llm
from bugfix_agent.trace import Trace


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

    assert (
        asyncio.run(ask_llm(llm, [], Trace(), 1, retry_waits=(0, 0, 0))).text == "Hello"
    )


def test_waits_longer_before_each_retry(monkeypatch):
    waits = []

    async def fake_sleep(seconds):
        waits.append(seconds)

    monkeypatch.setattr("bugfix_agent.llm.asyncio.sleep", fake_sleep)
    llm = FakeLLM(*[ModelRateLimitError()] * 3, AIMessage("Hello"))

    asyncio.run(ask_llm(llm, [], Trace(), 1))

    assert waits == [15, 30, 60]


def test_gives_up_after_the_last_retry():
    llm = FakeLLM(*[ModelRateLimitError()] * 5)

    with pytest.raises(ModelRateLimitError):
        asyncio.run(ask_llm(llm, [], Trace(), 1, retry_waits=(0, 0, 0)))

    assert len(llm.replies) == 1  # Four of the five replies were used.


def test_does_not_retry_a_wrong_key():
    llm = FakeLLM(ModelAuthenticationError(), AIMessage("Hello"))

    with pytest.raises(ModelAuthenticationError):
        asyncio.run(ask_llm(llm, [], Trace(), 1, retry_waits=(0, 0, 0)))

    assert len(llm.replies) == 1


def test_does_not_retry_a_daily_limit():
    error = ModelRateLimitError("quotaId: GenerateRequestsPerDayPerProjectPerModel")
    llm = FakeLLM(error, AIMessage("Hello"))

    with pytest.raises(ModelRateLimitError):
        asyncio.run(ask_llm(llm, [], Trace(), 1, retry_waits=(0, 0, 0)))

    assert len(llm.replies) == 1


@pytest.mark.parametrize("error", [httpx2.ConnectError, ConnectionError])
def test_retries_a_lost_connection_and_then_raises_a_model_error(error):
    llm = FakeLLM(error("offline"), AIMessage("Hello"))
    answer = asyncio.run(ask_llm(llm, [], Trace(), 1, retry_waits=(0,)))
    assert answer.text == "Hello"

    llm = FakeLLM(error("offline"), error("offline"))
    with pytest.raises(ModelConnectionError, match="offline"):
        asyncio.run(ask_llm(llm, [], Trace(), 1, retry_waits=(0,)))


def test_records_tokens_and_keeps_waiting_separate():
    usage = {"input_tokens": 100, "output_tokens": 7, "total_tokens": 107}
    error = ModelRateLimitError("limit reached")
    llm = FakeLLM(error, AIMessage("Hello", usage_metadata=usage))
    trace = Trace()

    asyncio.run(ask_llm(llm, [], trace, step=3, retry_waits=(0.2,)))

    retry, answer = trace.records
    assert (retry["type"], retry["step"], retry["wait_seconds"]) == ("retry", 3, 0.2)
    assert retry["message"] == "limit reached"
    assert (answer["type"], answer["step"]) == ("llm", 3)
    assert (answer["input_tokens"], answer["output_tokens"]) == (100, 7)
    assert answer["seconds"] < 0.2


def test_creates_the_default_model(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "not-a-real-key")

    assert "gemini-3.5-flash-lite" in create_llm().model
