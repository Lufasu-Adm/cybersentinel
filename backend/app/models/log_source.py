import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class LogSource(Base):
    __tablename__ = "log_sources"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    source_type: Mapped[str] = mapped_column(
        Enum(
            "WINDOWS_EVENT_LOG",
            "LINUX_SYSLOG",
            "NGINX",
            "APACHE",
            "APPLICATION",
            "DOCKER",
            "CUSTOM",
            name="log_source_type",
        ),
        nullable=False,
    )

    path: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    format: Mapped[str] = mapped_column(
        Enum(
            "JSON",
            "SYSLOG",
            "PLAIN_TEXT",
            "CSV",
            "CEF",
            "LEEF",
            name="log_format",
        ),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        Enum(
            "ACTIVE",
            "PAUSED",
            "ERROR",
            name="log_source_status",
        ),
        nullable=False,
        default="ACTIVE",
    )

    last_collected_at: Mapped[datetime | None] = mapped_column(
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
        back_populates="log_sources",
    )

    agent = relationship(
        "Agent",
        back_populates="log_sources",
    )

    security_events = relationship(
        "SecurityEvent",
        back_populates="log_source",
        cascade="all, delete-orphan",
    )
