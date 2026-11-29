"""Local LLM wrapper using LangChain."""
from typing import Union

from langchain_ollama import ChatOllama
from config import (
    LLM_PROVIDER,
    OLLAMA_BASE_URL,
    OLLAMA_KEEP_ALIVE,
    OLLAMA_MODEL,
    OLLAMA_NUM_CTX,
    OLLAMA_NUM_GPU,
    OLLAMA_TEMPERATURE,
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
)


def get_llm(temperature: float = None, timeout: int = 300) -> Union[ChatOllama, "ChatOpenAI"]:
    """Return a configured local chat model."""
    resolved_temperature = temperature if temperature is not None else OLLAMA_TEMPERATURE

    if LLM_PROVIDER == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            base_url=OPENAI_BASE_URL,
            api_key=OPENAI_API_KEY,
            model=OLLAMA_MODEL,
            temperature=resolved_temperature,
            timeout=timeout,
        )

    ollama_options = {}
    if OLLAMA_NUM_GPU:
        ollama_options["num_gpu"] = int(OLLAMA_NUM_GPU)

    return ChatOllama(
        base_url=OLLAMA_BASE_URL,
        model=OLLAMA_MODEL,
        temperature=resolved_temperature,
        timeout=timeout,
        num_ctx=OLLAMA_NUM_CTX,
        keep_alive=OLLAMA_KEEP_ALIVE,
        **ollama_options,
    )
