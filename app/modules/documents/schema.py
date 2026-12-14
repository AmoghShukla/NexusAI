from pydantic import BaseModel, Field, ConfigDict

class DocumentUploadRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1, max_length=100000)
    organization_id: int = Field(gt=0)

class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    organization_id: int
    chunk_count: int
    status: str

class DocumentSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    organization_id: int = Field(gt=0)
    limit: int = Field(default=5, ge=1, le=20)

class DocumentSearchResult(BaseModel):
    id: int
    filename: str
    snippet: str
    score: float

class DocumentSearchResponse(BaseModel):
    results: list[DocumentSearchResult]
    query: str
