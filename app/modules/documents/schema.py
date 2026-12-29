from pydantic import BaseModel, Field, ConfigDict, field_validator

class DocumentUploadRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1, max_length=100000)
    organization_id: int = Field(gt=0)

    @field_validator("filename", "content")
    @classmethod
    def reject_blank_upload_fields(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError("Null characters are not supported")
        if not value.strip():
            raise ValueError("Must contain non-whitespace characters")
        return value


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

    @field_validator("query")
    @classmethod
    def reject_null_query(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError("Null characters are not supported")
        return value

class DocumentSearchResult(BaseModel):
    id: int
    filename: str
    snippet: str
    score: float

class DocumentSearchResponse(BaseModel):
    results: list[DocumentSearchResult]
    query: str


class DocumentDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    filename: str
    content: str
