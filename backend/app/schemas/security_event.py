import uuid
from datetime import datetime
from ipaddress import IPv4Address, IPv6Address

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class SecurityEventCreate(BaseModel):
    log_source_id: uuid.UUID
    event_timestamp: datetime
    event_type: str
    severity: str = "INFO"
    source_ip: str | None = None
    source_port: int | None = Field(default=None, ge=1, le=65535)
    destination_ip: str | None = None
    destination_port: int | None = Field(default=None, ge=1, le=65535)
    protocol: str | None = Field(default=None, max_length=20)
    username: str | None = Field(default=None, max_length=255)
    hostname: str | None = Field(default=None, max_length=255)
    message: str | None = None
    raw_log: str = Field(min_length=1)
    parsed_data: dict | None = None


class SecurityEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    agent_id: uuid.UUID
    log_source_id: uuid.UUID
    event_timestamp: datetime
    event_type: str
    severity: str
    source_ip: IPv4Address | IPv6Address | None
    source_port: int | None
    destination_ip: IPv4Address | IPv6Address | None
    destination_port: int | None
    protocol: str | None
    username: str | None
    hostname: str | None
    message: str | None
    raw_log: str
    parsed_data: dict | None
    created_at: datetime

    @field_serializer("source_ip", "destination_ip")
    def serialize_ip(
        self,
        value: IPv4Address | IPv6Address | None,
    ) -> str | None:
        return str(value) if value is not None else None