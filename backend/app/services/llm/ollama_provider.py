import requests
from .base import LLMProvider


class OllamaProvider(LLMProvider):
    provider_name = "ollama"

    def generate(self, prompt, system_prompt=None):
        url = (self.base_url or "http://localhost:11434").rstrip("/")
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
            },
        }
        if system_prompt:
            payload["system"] = system_prompt

        response = requests.post(
            f"{url}/api/generate",
            json=payload,
            timeout=180,
        )
        response.raise_for_status()
        return response.json().get("response", "").strip()
