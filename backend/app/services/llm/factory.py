import os

from .ollama_provider import OllamaProvider
from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider
from .gemini_provider import GeminiProvider
from .bedrock_provider import BedrockProvider


PROVIDERS = {
    "ollama": OllamaProvider,
    "openai": OpenAIProvider,
    "anthropic": AnthropicProvider,
    "claude": AnthropicProvider,
    "gemini": GeminiProvider,
    "bedrock": BedrockProvider,
}


DEFAULTS = {
    "ollama": {
        "model": os.getenv(
            "OLLAMA_MODEL",
            "llama3.2:3b",
        ),
        "base_url": os.getenv(
            "OLLAMA_URL",
            "http://localhost:11434",
        ),
    },
    "openai": {
        "model": os.getenv(
            "LLM_MODEL",
            "gpt-4.1-mini",
        ),
    },
    "anthropic": {
        "model": os.getenv(
            "LLM_MODEL",
            "claude-3-5-haiku-latest",
        ),
    },
    "gemini": {
        "model": os.getenv(
            "LLM_MODEL",
            "gemini-2.0-flash",
        ),
    },
    "bedrock": {
        "model": os.getenv(
            "LLM_MODEL",
            "anthropic.claude-3-5-haiku-20241022-v1:0",
        ),
        "region": os.getenv(
            "AWS_REGION",
            "us-east-1",
        ),
    },
}


def _setting_map():
    # Avoid a hard dependency on Flask app context when the
    # module is imported.
    try:
        from ...models import Setting
        rows = Setting.query.all()
        return {
            row.key: row.value
            for row in rows
            if row.value is not None
        }
    except Exception:
        return {}


def get_llm_provider(
    provider=None,
    model=None,
    api_key=None,
    base_url=None,
    temperature=None,
    max_tokens=None,
):
    settings = _setting_map()

    provider = (
        provider
        or settings.get("LLM_PROVIDER")
        or os.getenv("LLM_PROVIDER", "ollama")
    ).lower()

    if provider not in PROVIDERS:
        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )

    defaults = DEFAULTS.get(provider, {})

    model = (
        model
        or settings.get("LLM_MODEL")
        or defaults.get("model")
        or os.getenv("LLM_MODEL")
    )

    api_key = (
        api_key
        if api_key is not None
        else settings.get("LLM_API_KEY")
        or os.getenv("LLM_API_KEY")
    )

    base_url = (
        base_url
        if base_url is not None
        else settings.get("LLM_BASE_URL")
        or defaults.get("base_url")
        or os.getenv("LLM_BASE_URL")
    )

    temperature = (
        temperature
        if temperature is not None
        else settings.get("LLM_TEMPERATURE")
        or os.getenv("LLM_TEMPERATURE", "0.2")
    )

    max_tokens = (
        max_tokens
        if max_tokens is not None
        else settings.get("LLM_MAX_TOKENS")
        or os.getenv("LLM_MAX_TOKENS", "1000")
    )

    kwargs = {}

    if provider == "bedrock":
        kwargs["region"] = (
            settings.get("AWS_REGION")
            or os.getenv("AWS_REGION", "us-east-1")
        )

    provider_cls = PROVIDERS[provider]

    return provider_cls(
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=temperature,
        max_tokens=max_tokens,
        **kwargs,
    )
