import json
import boto3
from .base import LLMProvider


class BedrockProvider(LLMProvider):
    provider_name = "bedrock"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        region = kwargs.get("region") or "us-east-1"
        self.client = boto3.client(
            "bedrock-runtime",
            region_name=region,
        )

    def generate(self, prompt, system_prompt=None):
        # This adapter targets Anthropic Claude models using
        # Bedrock's Messages API. Other Bedrock models can be
        # added as separate adapters.
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt,
                        }
                    ],
                }
            ],
        }

        if system_prompt:
            body["system"] = system_prompt

        response = self.client.invoke_model(
            modelId=self.model,
            body=json.dumps(body),
            contentType="application/json",
            accept="application/json",
        )

        payload = json.loads(
            response["body"].read()
        )

        return "\n".join(
            item.get("text", "")
            for item in payload.get("content", [])
            if item.get("type") == "text"
        ).strip()
