from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db import crud
from app.db.postgres import get_db
from app.schemas.search import SearchRequest, SearchResponse, SearchResult
from app.search.service import SearchService

router = APIRouter(prefix="/search", tags=["search"])


@router.post("", response_model=SearchResponse)
def search(request: SearchRequest, db: Session = Depends(get_db)) -> SearchResponse:
    return SearchService().search(db, request)


class SimilarRequest(BaseModel):
    segment_id: str
    modality: str = Field(default="auto", pattern="^(visual|text|audio|auto)$")
    top_k: int = Field(default=20, ge=1, le=100)


class SimilarResponse(BaseModel):
    query_segment_id: str
    results: list[SearchResult]


@router.post("/similar", response_model=SimilarResponse)
def similar_search(request: SimilarRequest, db: Session = Depends(get_db)) -> SimilarResponse:
    # Get the source segment
    segment = crud.get_segment(db, request.segment_id)
    if segment is None:
        raise HTTPException(status_code=404, detail="Segment not found")

    # Determine search query based on modality
    if request.modality == "visual":
        query = segment.caption_en or segment.caption_vi or ""
    elif request.modality == "text":
        query = segment.transcript or segment.ocr_text or ""
    elif request.modality == "audio":
        query = segment.transcript or ""
    else:  # auto
        query = segment.caption_en or segment.caption_vi or segment.transcript or segment.ocr_text or ""

    if not query:
        # Fallback: use objects as query
        if segment.objects:
            query = " ".join(segment.objects)
        else:
            return SimilarResponse(query_segment_id=request.segment_id, results=[])

    # Search for similar content
    search_request = SearchRequest(
        query=query,
        top_k=request.top_k,
        mode="interactive",
    )
    response = SearchService().search(db, search_request)

    # Filter out the source segment itself
    results = [r for r in response.results if r.segment_id != request.segment_id]

    return SimilarResponse(
        query_segment_id=request.segment_id,
        results=results[:request.top_k],
    )
