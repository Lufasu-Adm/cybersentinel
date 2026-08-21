import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LogSourceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    source_type: str
    path: str | None = Field(default=None, max_length=500)
    format: str
    status: str = "ACTIVE"


class LogSourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    agent_id: uuid.UUID
    name: str
    source_type: str
    path: str | None
    format: str
    status: str
    last_collected_at: datetime | None
    created_at: datetime
    updated_at: datetime