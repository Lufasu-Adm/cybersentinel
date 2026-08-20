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
from sqlalchemy.dialects.postgresql import INET, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class SecurityEvent(Base):
    __tablename__ = "security_events"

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

    agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
    )

    log_source_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("log_sources.id", ondelete="CASCADE"),
        nullable=False,
    )

    event_timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    event_type: Mapped[str] = mapped_column(
        Enum(
            "AUTHENTICATION",
            "NETWORK",
            "PROCESS",
            "FILE",
            "WEB",
            "SYSTEM",
            "APPLICATION",
            "SECURITY",
            "OTHER",
            name="security_event_type",
        ),
        nullable=False,
    )

    severity: Mapped[str] = mapped_column(
        Enum(
            "INFO",
            "LOW",
            "MEDIUM",
            "HIGH",
            "CRITICAL",
            name="event_severity",
        ),
        nullable=False,
        default="INFO",
    )

    source_ip: Mapped[str | None] = mapped_column(
        INET,
        nullable=True,
    )

    source_port: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    destination_ip: Mapped[str | None] = mapped_column(
        INET,
        nullable=True,
    )

    destination_port: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    protocol: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    username: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    hostname: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    raw_log: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    parsed_data: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    project = relationship(
        "Project",
        back_populates="security_events",
    )

    agent = relationship(
        "Agent",
        back_populates="security_events",
    )

    log_source = relationship(
        "LogSource",
        back_populates="security_events",
    )

    alerts = relationship(
        "Alert",
        back_populates="event",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index(
            "ix_security_events_project_timestamp",
            "project_id",
            "event_timestamp",
        ),
        Index(
            "ix_security_events_agent_timestamp",
            "agent_id",
            "event_timestamp",
        ),
        Index(
            "ix_security_events_source_timestamp",
            "log_source_id",
            "event_timestamp",
        ),
        Index(
            "ix_security_events_type_timestamp",
            "event_type",
            "event_timestamp",
        ),
        Index(
            "ix_security_events_severity_timestamp",
            "severity",
            "event_timestamp",
        ),
    )