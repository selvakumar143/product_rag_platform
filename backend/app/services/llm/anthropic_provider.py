from anthropic import Anthropic
from .base import LLMProvider


class AnthropicProvider(LLMProvider):
    provider_name = "anthropic"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.client = Anthropic(
            api_key=self.api_key,
            base_url=self.base_url or None,
        )

    def generate(self, prompt, system_prompt=None):
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system=system_prompt or "",
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        parts = []
        for block in response.content:
            if getattr(block, "type", None) == "text":
                parts.append(block.text)

        return "\n".join(parts).strip()
