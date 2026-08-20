import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import INET, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
    )

    rule_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("detection_rules.id", ondelete="CASCADE"),
        nullable=False,
    )

    event_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("security_events.id", ondelete="CASCADE"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    severity: Mapped[str] = mapped_column(
        Enum(
            "INFO",
            "LOW",
            "MEDIUM",
            "HIGH",
            "CRITICAL",
            name="alert_severity",
        ),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        Enum(
            "OPEN",
            "ACKNOWLEDGED",
            "RESOLVED",
            "FALSE_POSITIVE",
            name="alert_status",
        ),
        nullable=False,
        default="OPEN",
    )

    source_ip: Mapped[str | None] = mapped_column(
        INET,
        nullable=True,
    )

    destination_ip: Mapped[str | None] = mapped_column(
        INET,
        nullable=True,
    )

    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    occurrence_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
    )

    acknowledged_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    project = relationship(
        "Project",
        back_populates="alerts",
    )

    rule = relationship(
        "DetectionRule",
        back_populates="alerts",
    )

    event = relationship(
        "SecurityEvent",
        back_populates="alerts", 
    )

    __table_args__ = (
        Index(
            "ix_alerts_project_status",
            "project_id",
            "status",
        ),
        Index(
            "ix_alerts_project_severity",
            "project_id",
            "severity",
        ),
        Index(
            "ix_alerts_project_last_seen",
            "project_id",
            "last_seen_at",
        ),
    )