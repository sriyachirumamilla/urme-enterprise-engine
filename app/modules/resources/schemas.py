from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime
from app.modules.resources.models import ResourceStatus

class ResourceCreate(BaseModel):
    name: str = Field(..., example="Enterprise Cloud Server Alpha")
    resource_metadata: Optional[Dict[str, Any]] = Field(default=None, example={"region": "us-east-1"})

class ResourceResponse(BaseModel):
    id: UUID
    name: str
    status: ResourceStatus
    resource_metadata: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True