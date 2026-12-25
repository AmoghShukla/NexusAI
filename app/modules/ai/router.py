from fastapi import APIRouter, Depends, status
from app.modules.ai.schema import GroqPromptRequest, GroqAIResponse
from app.modules.ai.service import GroqProviderService

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])

def get_groq_service() -> GroqProviderService:
    return GroqProviderService()

@router.post("/completions", response_model=GroqAIResponse, status_code=status.HTTP_200_OK)
async def generate_completion(
    payload: GroqPromptRequest,
    service: GroqProviderService = Depends(get_groq_service)
) -> GroqAIResponse:
    return service.generate_completion(payload.prompt, payload.temperature)
