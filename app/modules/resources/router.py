from sqlalchemy import text, cast, String
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID

from app.core.database import get_db
from app.core.security import decode_access_token
from app.modules.resources.models import Resource, ResourceStatus
from app.modules.resources.schemas import ResourceCreate, ResourceResponse

router = APIRouter(prefix="/resources", tags=["Resources Engine"])

@router.post("/", response_model=ResourceResponse, status_code=status.HTTP_201_CREATED)
async def create_resource(
    payload: ResourceCreate,
    db: AsyncSession = Depends(get_db),
    token_payload: dict = Depends(decode_access_token)
):
    new_resource = Resource(
        name=payload.name,
        resource_metadata=payload.resource_metadata,
        status=ResourceStatus.PENDING
    )
    db.add(new_resource)
    await db.commit()
    await db.refresh(new_resource)
    return new_resource

@router.post("/process-next", response_model=ResourceResponse)
async def process_next_resource(
    db: AsyncSession = Depends(get_db),
    token_payload: dict = Depends(decode_access_token)
):
    
    stmt = (
        select(Resource)
        .where(cast(Resource.status, String) == ResourceStatus.PENDING.value)
        .order_by(Resource.created_at.asc())
        .with_for_update(skip_locked=True)
        .limit(1)
    )
    result = await db.execute(stmt)
    resource = result.scalars().first()

    if not resource:
        raise HTTPException(status_code=404, detail="No pending resources available to process")
    
    
    resource.status = ResourceStatus.PROCESSING
    await db.commit()
    await db.refresh(resource)
    
    return resource