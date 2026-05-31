from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db import crud
from app.db.models import Segment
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


class TimelineSegment(BaseModel):
    segment_id: str
    start_time: float
    end_time: float
    preview_image: str | None = None
    caption: str | None = None
    objects: list[str] = []


class TimelineResponse(BaseModel):
    asset_id: str
    segments: list[TimelineSegment]


@router.get("/timeline/{asset_id}", response_model=TimelineResponse)
def get_timeline(asset_id: str, db: Session = Depends(get_db)) -> TimelineResponse:
    segments = crud.list_segments_by_asset(db, asset_id)
    if not segments:
        raise HTTPException(status_code=404, detail="No segments found for asset")

    timeline_segments = []
    for seg in segments:
        timeline_segments.append(
            TimelineSegment(
                segment_id=seg.segment_id,
                start_time=seg.start_time or 0.0,
                end_time=seg.end_time or 0.0,
                preview_image=seg.representative_frame_path,
                caption=seg.caption_en or seg.caption_vi,
                objects=seg.objects or [],
            )
        )

    return TimelineResponse(asset_id=asset_id, segments=timeline_segments)


class ContextRequest(BaseModel):
    segment_id: str
    window_before: int = Field(default=2, ge=0, le=10)
    window_after: int = Field(default=2, ge=0, le=10)


class ContextResponse(BaseModel):
    center_segment_id: str
    before: list[TimelineSegment]
    center: TimelineSegment | None = None
    after: list[TimelineSegment]


@router.post("/context", response_model=ContextResponse)
def get_context(request: ContextRequest, db: Session = Depends(get_db)) -> ContextResponse:
    # Get the center segment
    center = crud.get_segment(db, request.segment_id)
    if center is None:
        raise HTTPException(status_code=404, detail="Segment not found")

    # Get all segments for the same asset
    all_segments = crud.list_segments_by_asset(db, center.asset_id)

    # Sort by start_time
    all_segments.sort(key=lambda s: s.start_time or 0.0)

    # Find the index of the center segment
    center_idx = None
    for i, seg in enumerate(all_segments):
        if seg.segment_id == request.segment_id:
            center_idx = i
            break

    if center_idx is None:
        raise HTTPException(status_code=404, detail="Segment not found in asset timeline")

    # Get before and after segments
    before_start = max(0, center_idx - request.window_before)
    after_end = min(len(all_segments), center_idx + request.window_after + 1)

    before_segments = [
        TimelineSegment(
            segment_id=seg.segment_id,
            start_time=seg.start_time or 0.0,
            end_time=seg.end_time or 0.0,
            preview_image=seg.representative_frame_path,
            caption=seg.caption_en or seg.caption_vi,
            objects=seg.objects or [],
        )
        for seg in all_segments[before_start:center_idx]
    ]

    center_segment = TimelineSegment(
        segment_id=center.segment_id,
        start_time=center.start_time or 0.0,
        end_time=center.end_time or 0.0,
        preview_image=center.representative_frame_path,
        caption=center.caption_en or center.caption_vi,
        objects=center.objects or [],
    )

    after_segments = [
        TimelineSegment(
            segment_id=seg.segment_id,
            start_time=seg.start_time or 0.0,
            end_time=seg.end_time or 0.0,
            preview_image=seg.representative_frame_path,
            caption=seg.caption_en or seg.caption_vi,
            objects=seg.objects or [],
        )
        for seg in all_segments[center_idx + 1:after_end]
    ]

    return ContextResponse(
        center_segment_id=request.segment_id,
        before=before_segments,
        center=center_segment,
        after=after_segments,
    )
