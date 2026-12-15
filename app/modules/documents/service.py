from app.modules.documents.schema import (
    DocumentUploadRequest,
    DocumentResponse,
    DocumentSearchRequest,
    DocumentSearchResponse,
    DocumentSearchResult,
)

class DocumentService:
    def __init__(self) -> None:
        pass

    def ingest_document(self, payload: DocumentUploadRequest) -> DocumentResponse:
        chunk_count = max(1, len(payload.content.split()) // 200)
        return DocumentResponse(
            id=42,
            filename=payload.filename,
            organization_id=payload.organization_id,
            chunk_count=chunk_count,
            status="indexed"
        )

    def search_documents(self, payload: DocumentSearchRequest) -> DocumentSearchResponse:
        sample_result = DocumentSearchResult(
            id=42,
            filename="enterprise_guide.pdf",
            snippet=f"Relevant excerpt matching query: {payload.query}",
            score=0.92
        )
        return DocumentSearchResponse(
            results=[sample_result],
            query=payload.query
        )
