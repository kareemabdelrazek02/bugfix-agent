"""Creates the LLM and sends requests to it."""

import asyncio
import time
from collections.abc import Sequence

import httpx2
from langchain.chat_models import init_chat_model
from langchain_core.exceptions import ModelConnectionError, ModelError
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage

from bugfix_agent.trace import Trace

DEFAULT_MODEL = "google_genai:gemini-3.5-flash-lite"

# Seconds to wait before each retry. Together they outlast a limit per minute.
RETRY_WAITS = (15, 30, 60)

# Part of the name that Gemini gives to a daily limit in its error message.
DAILY_LIMIT = "PerDay"


def create_llm(model: str = DEFAULT_MODEL) -> BaseChatModel:
    """Create an LLM from a name in the form "provider:model"."""
    # ask_llm() does the retrying, so the provider's own retries are kept minimal.
    return init_chat_model(model, max_retries=1)


async def send(llm: BaseChatModel, messages: list[BaseMessage]) -> AIMessage:
    """Send one request, and raise every connection problem as a ModelError."""
    try:
        return await llm.ainvoke(messages)
    except (httpx2.TransportError, ConnectionError) as error:
        # The Gemini and Ollama packages do not convert these themselves.
        raise ModelConnectionError(f"No connection to the LLM: {error}") from error


async def ask_llm(
    llm: BaseChatModel,
    messages: list[BaseMessage],
    trace: Trace,
    step: int,
    retry_waits: Sequence[float] = RETRY_WAITS,
) -> AIMessage:
    """Send the conversation to the LLM, and retry after temporary errors.

    Temporary errors are limits per minute, overloaded servers and lost connections.
    Others, such as a wrong API key or a daily limit, are raised immediately.
    """
    retries = 0
    while True:
        start = time.perf_counter()
        try:
            answer = await send(llm, messages)
            break
        except ModelError as error:
            is_temporary = error.is_retryable and DAILY_LIMIT not in str(error)
            if not is_temporary or retries == len(retry_waits):
                raise
            wait = retry_waits[retries]
            retries += 1
            # Recorded separately, so that waiting does not count as LLM time.
            trace.record(
                "retry",
                step=step,
                error=type(error).__name__,
                message=str(error),
                wait_seconds=wait,
            )
            print(f"{type(error).__name__}: trying again in {wait} seconds.")
            await asyncio.sleep(wait)

    usage = answer.usage_metadata or {}
    trace.record(
        "llm",
        step=step,
        seconds=round(time.perf_counter() - start, 3),
        input_tokens=usage.get("input_tokens"),
        output_tokens=usage.get("output_tokens"),
        text=answer.text,
    )
    return answer
