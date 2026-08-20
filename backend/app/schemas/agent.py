import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AgentCreate(BaseModel):
    project_id: uuid.UUID
    name: str = Field(min_length=1, max_length=100)
    hostname: str = Field(min_length=1, max_length=255)
    os: str = Field(min_length=1, max_length=100)
    agent_version: str = Field(min_length=1, max_length=50)
    ip_address: str | None = Field(default=None, max_length=45)


class AgentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    hostname: str
    os: str
    agent_version: str
    ip_address: str | None
    status: str
    last_heartbeat: datetime | None
    registered_at: datetime
    created_at: datetime
    updated_at: datetime