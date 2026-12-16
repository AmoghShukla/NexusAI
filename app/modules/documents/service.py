from fastapi import HTTPException, status
from sqlalchemy import Column, ForeignKey, Integer, String, Text, select
from sqlalchemy.orm import Session

from app.modules.auth.models import Base
from app.modules.documents.schema import (
    DocumentDetail,
    DocumentUploadRequest,
    DocumentResponse,
    DocumentSearchRequest,
    DocumentSearchResponse,
    DocumentSearchResult,
)


class StoredDocument(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), index=True, nullable=False)
    filename = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)


class DocumentService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def ingest_document(self, payload: DocumentUploadRequest) -> DocumentResponse:
        document = StoredDocument(
            organization_id=payload.organization_id,
            filename=payload.filename,
            content=payload.content,
        )
        self.session.add(document)
        self.session.flush()
        self.session.commit()
        return DocumentResponse(
            id=document.id,
            filename=payload.filename,
            organization_id=payload.organization_id,
            chunk_count=max(1, (len(payload.content.split()) + 199) // 200),
            status="indexed",
        )

    def search_documents(self, payload: DocumentSearchRequest) -> DocumentSearchResponse:
        query = payload.query.strip()
        if not query:
            return DocumentSearchResponse(results=[], query=payload.query)
        statement = (
            select(StoredDocument)
            .where(StoredDocument.organization_id == payload.organization_id)
            .where(StoredDocument.content.icontains(query, autoescape=True))
            .order_by(StoredDocument.id)
            .limit(payload.limit)
        )
        results = []
        for document in self.session.scalars(statement):
            start = max(0, document.content.lower().find(query.lower()) - 60)
            results.append(DocumentSearchResult(
                id=document.id,
                filename=document.filename,
                snippet=document.content[start:start + max(240, len(query) + 120)],
                score=1.0,
            ))
        return DocumentSearchResponse(results=results, query=payload.query)


    def read_document(self, organization_id: int, document_id: int) -> DocumentDetail:
        document = self.session.scalar(
            select(StoredDocument).where(
                StoredDocument.organization_id == organization_id,
                StoredDocument.id == document_id,
            )
        )
        if document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
        return DocumentDetail.model_validate(document)
