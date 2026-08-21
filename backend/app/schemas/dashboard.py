import uuid
from datetime import datetime
from ipaddress import IPv4Address, IPv6Address

from pydantic import BaseModel, ConfigDict, field_serializer


class DashboardSummaryResponse(BaseModel):
    total_events: int
    open_alerts: int
    critical_alerts: int
    high_alerts: int


class DashboardAlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str | None
    severity: str
    status: str
    source_ip: IPv4Address | IPv6Address | None
    destination_ip: IPv4Address | IPv6Address | None
    first_seen_at: datetime
    last_seen_at: datetime
    occurrence_count: int

    @field_serializer("source_ip", "destination_ip")
    def serialize_ip(
        self,
        value: IPv4Address | IPv6Address | None,
    ) -> str | None:
        return str(value) if value is not None else None


class EventTimelineItem(BaseModel):
    timestamp: datetime
    count: int


class TopSourceItem(BaseModel):
    source_ip: str
    count: int