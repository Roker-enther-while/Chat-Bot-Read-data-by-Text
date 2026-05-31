from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db import crud
from app.db.postgres import get_db
from app.ingestion.audio_processor import AudioProcessor
from app.ingestion.image_processor import ImageProcessor
from app.ingestion.text_processor import TextProcessor
from app.ingestion.video_processor import VideoProcessor
from app.schemas.ingestion import IngestionRequest, IngestionResult

router = APIRouter(prefix="/assets", tags=["ingestion"])


def _run_ingestion_job(job_id: str, asset_id: str, request_dict: dict, settings: Settings) -> None:
    """Run ingestion in background."""
    from app.db.postgres import SessionLocal

    db = SessionLocal()
    try:
        job = crud.get_ingestion_job(db, job_id)
        if job is None:
            return

        crud.update_ingestion_job(db, job, status="running", progress=0.1)

        asset = crud.get_asset_by_id(db, asset_id)
        if asset is None:
            crud.update_ingestion_job(db, job, status="failed", message="Asset not found")
            return

        request = IngestionRequest(**request_dict)

        if asset.asset_type == "image":
            processor = ImageProcessor(db=db, settings=settings)
        elif asset.asset_type == "video":
            processor = VideoProcessor(db=db, settings=settings)
        elif asset.asset_type == "audio":
            processor = AudioProcessor(db=db, settings=settings)
        elif asset.asset_type == "text":
            processor = TextProcessor(db=db, settings=settings)
        else:
            crud.update_ingestion_job(db, job, status="failed", message=f"Unsupported asset type: {asset.asset_type}")
            return

        crud.update_ingestion_job(db, job, progress=0.5)

        result = processor.process(asset, request)

        crud.update_ingestion_job(
            db,
            job,
            status="completed" if result.status != "failed" else "failed",
            progress=1.0,
            message=result.status,
            warnings=result.warnings,
        )
    except Exception as exc:
        job = crud.get_ingestion_job(db, job_id)
        if job:
            crud.update_ingestion_job(db, job, status="failed", message=str(exc))
    finally:
        db.close()


@router.post("/{asset_id}/ingest", response_model=IngestionResult)
def ingest_asset(
    asset_id: str,
    request: IngestionRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> IngestionResult:
    asset = crud.get_asset_by_id(db, asset_id)
    if asset is None:
        raise HTTPException(status_code=404, detail="Asset not found")

    if asset.asset_type == "image":
        processor = ImageProcessor(db=db, settings=settings)
    elif asset.asset_type == "video":
        processor = VideoProcessor(db=db, settings=settings)
    elif asset.asset_type == "audio":
        processor = AudioProcessor(db=db, settings=settings)
    elif asset.asset_type == "text":
        processor = TextProcessor(db=db, settings=settings)
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Ingestion not supported for asset_type={asset.asset_type}",
        )

    result = processor.process(asset, request)
    if result.status == "failed":
        raise HTTPException(status_code=400, detail=result.model_dump())
    return result


class IngestionJobResponse(BaseModel):
    job_id: str
    asset_id: str
    status: str
    progress: float
    message: str | None = None
    warnings: list[str] = []


class IngestionAsyncRequest(IngestionRequest):
    async_mode: bool = False


@router.post("/{asset_id}/ingest/async", response_model=IngestionJobResponse)
def ingest_asset_async(
    asset_id: str,
    request: IngestionAsyncRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> IngestionJobResponse:
    asset = crud.get_asset_by_id(db, asset_id)
    if asset is None:
        raise HTTPException(status_code=404, detail="Asset not found")

    job_id = f"job_{uuid4().hex}"
    job = crud.create_ingestion_job(db, asset_id=asset_id, job_id=job_id)

    background_tasks.add_task(
        _run_ingestion_job,
        job_id=job_id,
        asset_id=asset_id,
        request_dict=request.model_dump(),
        settings=settings,
    )

    return IngestionJobResponse(
        job_id=job.job_id,
        asset_id=job.asset_id,
        status=job.status,
        progress=job.progress,
    )


@router.get("/jobs/{job_id}", response_model=IngestionJobResponse)
def get_job_status(
    job_id: str,
    db: Session = Depends(get_db),
) -> IngestionJobResponse:
    job = crud.get_ingestion_job(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return IngestionJobResponse(
        job_id=job.job_id,
        asset_id=job.asset_id,
        status=job.status,
        progress=job.progress,
        message=job.message,
        warnings=job.warnings or [],
    )


@router.get("/jobs", response_model=list[IngestionJobResponse])
def list_jobs(
    asset_id: str | None = None,
    db: Session = Depends(get_db),
) -> list[IngestionJobResponse]:
    jobs = crud.list_ingestion_jobs(db, asset_id=asset_id)
    return [
        IngestionJobResponse(
            job_id=job.job_id,
            asset_id=job.asset_id,
            status=job.status,
            progress=job.progress,
            message=job.message,
            warnings=job.warnings or [],
        )
        for job in jobs
    ]
