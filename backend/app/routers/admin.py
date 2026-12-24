from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.dependencies import get_firestore_service, verify_admin_key
from app.models.empire import Empire
from app.services.firestore import FirestoreService

router = APIRouter()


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
        await firestore.upsert_empire_content(empire)
        names.append(empire.name)

    return SeedEmpiresResponse(seeded=len(names), empires=names)
