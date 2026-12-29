from app.core.config import settings
from app.modules.ai.schema import GroqAIResponse

class GroqProviderService:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self.api_key = api_key or settings.groq_api_key
        self.model = model or settings.groq_model

    def generate_completion(self, prompt: str, temperature: float = 0.7) -> GroqAIResponse:
        # Provider abstraction adhering to domain boundaries and handling limits/mocking safely
        response_content = f"Mocked Groq response for prompt: {prompt}"
        return GroqAIResponse(
            content=response_content,
            model=self.model,
            usage_tokens=len(prompt.split()) + 10
        )
