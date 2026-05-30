from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class SearchRequest(BaseModel):
    query: str
    mode: str = "interactive"
    top_k: int = Field(default=20, ge=1, le=100)


class SearchLogBase(BaseModel):
    query: str
    parsed_query: dict[str, Any] | None = None
    retriever_outputs: dict[str, Any] | list[Any] | None = None
    final_results: dict[str, Any] | list[Any] | None = None
    latency_ms: int | None = None
    mode: str | None = None


class SearchLogCreate(SearchLogBase):
    search_id: str


class SearchLogRead(SearchLogCreate):
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
