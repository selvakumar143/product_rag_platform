from abc import ABC, abstractmethod


class LLMProvider(ABC):
    provider_name = "base"

    def __init__(
        self,
        model,
        api_key=None,
        base_url=None,
        temperature=0.2,
        max_tokens=1000,
        **kwargs,
    ):
        self.model = model
        self.api_key = api_key
        self.base_url = base_url
        self.temperature = float(temperature)
        self.max_tokens = int(max_tokens)
        self.kwargs = kwargs

    @abstractmethod
    def generate(self, prompt, system_prompt=None):
        raise NotImplementedError

    def test_connection(self):
        text = self.generate(
            "Reply with exactly: CONNECTION_OK",
            system_prompt="You are a connectivity test assistant.",
        )
        return "CONNECTION_OK" in text.upper()
