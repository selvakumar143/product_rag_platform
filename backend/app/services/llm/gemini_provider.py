from google import genai
from google.genai import types
from .base import LLMProvider


class GeminiProvider(LLMProvider):
    provider_name = "gemini"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.client = genai.Client(
            api_key=self.api_key
        )

    def generate(self, prompt, system_prompt=None):
        config = types.GenerateContentConfig(
            temperature=self.temperature,
            max_output_tokens=self.max_tokens,
            system_instruction=system_prompt or None,
        )
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )
        return (response.text or "").strip()
