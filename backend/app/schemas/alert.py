import uuid
from datetime import datetime
from ipaddress import IPv4Address, IPv6Address

from pydantic import BaseModel, ConfigDict, field_serializer


class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    rule_id: uuid.UUID
    event_id: uuid.UUID

    title: str
    description: str | None

    severity: str
    status: str

    source_ip: IPv4Address | IPv6Address | None
    destination_ip: IPv4Address | IPv6Address | None

    first_seen_at: datetime
    last_seen_at: datetime

    occurrence_count: int

    acknowledged_at: datetime | None
    resolved_at: datetime | None

    created_at: datetime
    updated_at: datetime

    @field_serializer("source_ip", "destination_ip")
    def serialize_ip(
        self,
        value: IPv4Address | IPv6Address | None,
    ) -> str | None:
        return str(value) if value is not None else None