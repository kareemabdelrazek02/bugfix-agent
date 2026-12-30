"""Creates the LLM and sends requests to it."""

import asyncio
import time
from collections.abc import Sequence

from langchain.chat_models import init_chat_model
from langchain_core.exceptions import ModelError
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage

from bugfix_agent.trace import Trace

DEFAULT_MODEL = "google_genai:gemini-3.8-flash"

# Seconds to wait before each retry. Together they outlast a limit per minute.
RETRY_WAITS = (15, 30, 60)


def create_llm(model: str = DEFAULT_MODEL) -> BaseChatModel:
    """Create an LLM from a name in the form "provider:model"."""
    # ask_llm() does the retrying, so the provider's own retries are kept minimal.
    return init_chat_model(model, max_retries=1)


async def ask_llm(
    llm: BaseChatModel,
    messages: list[BaseMessage],
    trace: Trace,
    step: int,
    retry_waits: Sequence[float] = RETRY_WAITS,
) -> AIMessage:
    """Send the conversation to the LLM, and retry after temporary errors.

    Temporary errors are rate limits, overloaded servers and lost connections.
    Other errors, such as a wrong API key, are raised immediately.
    """
    retries = 0
    while True:
        start = time.perf_counter()
        try:
            answer = await llm.ainvoke(messages)
            break
        except ModelError as error:
            if not error.is_retryable or retries == len(retry_waits):
                raise
            wait = retry_waits[retries]
            retries += 1
            # Recorded separately, so that waiting does not count as LLM time.
            trace.record(
                "retry", step=step, error=type(error).__name__, wait_seconds=wait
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
