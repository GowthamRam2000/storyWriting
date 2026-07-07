from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated, Any

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from pydantic import BaseModel

from app.dependencies import get_firestore_service, verify_admin_key
from app.models.empire import Empire
from app.services.firestore import FirestoreService

router = APIRouter()


class AdminJobResponse(BaseModel):
    job_id: str
    status: str


class AdminStatusResponse(BaseModel):
    job_id: str
    status: str
    result: dict[str, Any] | None


class SeedEmpiresResponse(BaseModel):
    seeded: int
    empires: list[str]


@router.post("/seed/empires", response_model=SeedEmpiresResponse)
async def seed_empires(
    _admin: Annotated[None, Depends(verify_admin_key)],
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
) -> SeedEmpiresResponse:
    """Re-seed empire fact sheets into Firestore."""
    from pathlib import Path

    import yaml

    sheets_dir = Path(__file__).resolve().parents[3] / "scripts" / "empire_fact_sheets"
    empires: list[Empire] = []
    for sheet_path in sorted(sheets_dir.glob("*.yaml")):
        with open(sheet_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if isinstance(data, dict):
            empires.append(Empire(**data))

    names: list[str] = []
    for empire in empires:
        await firestore.create_empire(empire)
        names.append(empire.name)

    return SeedEmpiresResponse(seeded=len(names), empires=names)


@router.post(
    "/generate/empire/{empire_id}",
    response_model=AdminJobResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_empire_stories(
    empire_id: str,
    background_tasks: BackgroundTasks,
    _admin: Annotated[None, Depends(verify_admin_key)],
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
    count: Annotated[int, Query(ge=1, le=20)] = 1,
) -> AdminJobResponse:
    """Queue story generation for an empire using the LangGraph pipeline."""
    item = await firestore.get_empire(empire_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empire not found",
        )
    job_id = f"gen-{empire_id}-{datetime.now(UTC).strftime('%Y%m%d%H%M%S')}"
    if hasattr(firestore, "create_generation_job"):
        await firestore.create_generation_job(
            job_id,
            {
                "job_id": job_id,
                "empire_id": empire_id,
                "status": "queued",
                "requested_count": count,
                "created_at": datetime.now(UTC),
            },
        )
    background_tasks.add_task(_run_generation_job, job_id, empire_id, count)
    return AdminJobResponse(
        job_id=job_id,
        status="queued",
    )


@router.get("/status/{job_id}", response_model=AdminStatusResponse)
async def admin_status(
    job_id: str,
    _admin: Annotated[None, Depends(verify_admin_key)],
    firestore: Annotated[FirestoreService, Depends(get_firestore_service)],
) -> AdminStatusResponse:
    """Check status of a generation job."""
    job = (
        await firestore.get_generation_job(job_id)
        if hasattr(firestore, "get_generation_job")
        else None
    )
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Job not found"
        )
    return AdminStatusResponse(
        job_id=job_id, status=str(job.get("status", "unknown")), result=job
    )


async def _run_generation_job(job_id: str, empire_id: str, count: int) -> None:
    from app.pipeline.generator import StoryGenerator

    firestore = FirestoreService()
    await firestore.update_generation_job(
        job_id,
        {
            "status": "running",
            "started_at": datetime.now(UTC),
            "completed": 0,
            "failed": 0,
        },
    )
    generator = StoryGenerator()
    results: list[dict[str, Any]] = []
    failed = 0
    for _ in range(count):
        try:
            state = await generator.generate(empire_id=empire_id)
            results.append(
                {
                    "story_id": state.get("story_id"),
                    "status": state.get("generation_status"),
                    "qa_score": state.get("qa_score"),
                    "error": state.get("error"),
                }
            )
            if state.get("generation_status") != "completed":
                failed += 1
        except Exception as exc:
            failed += 1
            results.append({"status": "failed", "error": str(exc)})
    await firestore.update_generation_job(
        job_id,
        {
            "status": "completed" if failed == 0 else "completed_with_failures",
            "completed": count - failed,
            "failed": failed,
            "results": results,
            "finished_at": datetime.now(UTC),
        },
    )
