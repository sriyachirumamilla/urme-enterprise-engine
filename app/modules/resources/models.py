import enum
from sqlalchemy import Column, String, Enum, DateTime, text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.core.database import Base
import uuid

class ResourceStatus(str, enum.Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    LOCKED = "LOCKED"
    COMPLETED = "COMPLETED"

class Resource(Base):
    __tablename__ = "resources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    status = Column(Enum(ResourceStatus), default=ResourceStatus.PENDING, nullable=False)
    resource_metadata = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=text("CURRENT_TIMESTAMP"), nullable=False)