from adapters.providers.text_generation.base import (
    TextGenerationProviderAdapter,
    TextGenerationResult,
)


class DefaultLLMTextGenerationAdapter(TextGenerationProviderAdapter):
    provider_name = "default_llm"

    def generate(self, prompt: str) -> TextGenerationResult:
        return TextGenerationResult(text="", metadata={"prompt": prompt})
