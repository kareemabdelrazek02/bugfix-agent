"""Creates the LLM and sends requests to it."""

import asyncio
from collections.abc import Sequence

from langchain.chat_models import init_chat_model
from langchain_core.exceptions import ModelError
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage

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
    retry_waits: Sequence[float] = RETRY_WAITS,
) -> AIMessage:
    """Send the conversation to the LLM, and retry after temporary errors.

    Temporary errors are rate limits, overloaded servers and lost connections.
    Other errors, such as a wrong API key, are raised immediately.
    """
    for wait in retry_waits:
        try:
            return await llm.ainvoke(messages)
        except ModelError as error:
            if not error.is_retryable:
                raise
            print(f"{type(error).__name__}: trying again in {wait} seconds.")
            await asyncio.sleep(wait)
    return await llm.ainvoke(messages)
