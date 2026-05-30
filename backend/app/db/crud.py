from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Asset, EvidenceItem, SearchLog, Segment
from app.schemas.asset import AssetCreate, SegmentCreate
from app.schemas.evidence import EvidenceItemCreate
from app.schemas.search import SearchLogCreate


def create_asset(db: Session, asset_in: AssetCreate) -> Asset:
    asset = Asset(**asset_in.model_dump(by_alias=False))
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


def get_asset(db: Session, asset_id: str) -> Asset | None:
    return db.get(Asset, asset_id)


def list_assets(db: Session, *, offset: int = 0, limit: int = 100) -> list[Asset]:
    stmt = select(Asset).order_by(Asset.created_at.desc(), Asset.asset_id).offset(offset).limit(limit)
    return list(db.scalars(stmt))


def create_segment(db: Session, segment_in: SegmentCreate) -> Segment:
    segment = Segment(**segment_in.model_dump(by_alias=False))
    db.add(segment)
    db.commit()
    db.refresh(segment)
    return segment


def get_segment(db: Session, segment_id: str) -> Segment | None:
    return db.get(Segment, segment_id)


def list_segments_by_asset(
    db: Session,
    asset_id: str,
    *,
    offset: int = 0,
    limit: int = 100,
) -> list[Segment]:
    stmt = (
        select(Segment)
        .where(Segment.asset_id == asset_id)
        .order_by(Segment.start_time.asc().nulls_last(), Segment.segment_id)
        .offset(offset)
        .limit(limit)
    )
    return list(db.scalars(stmt))


def create_evidence_item(db: Session, evidence_in: EvidenceItemCreate) -> EvidenceItem:
    evidence_item = EvidenceItem(**evidence_in.model_dump())
    db.add(evidence_item)
    db.commit()
    db.refresh(evidence_item)
    return evidence_item


def list_evidence_by_segment(
    db: Session,
    segment_id: str,
    *,
    offset: int = 0,
    limit: int = 100,
) -> list[EvidenceItem]:
    stmt = (
        select(EvidenceItem)
        .where(EvidenceItem.segment_id == segment_id)
        .order_by(EvidenceItem.created_at.asc(), EvidenceItem.evidence_id)
        .offset(offset)
        .limit(limit)
    )
    return list(db.scalars(stmt))


def create_search_log(db: Session, search_log_in: SearchLogCreate) -> SearchLog:
    search_log = SearchLog(**search_log_in.model_dump())
    db.add(search_log)
    db.commit()
    db.refresh(search_log)
    return search_log
