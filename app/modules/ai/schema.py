from pydantic import BaseModel, Field

class GroqPromptRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)

class GroqAIResponse(BaseModel):
    content: str
    model: str
    usage_tokens: int
