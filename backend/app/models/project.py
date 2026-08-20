import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    owner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    environment: Mapped[str] = mapped_column(
        Enum(
            "DEVELOPMENT",
            "STAGING",
            "PRODUCTION",
            "LABORATORY",
            name="project_environment",
        ),
        nullable=False,
        default="LABORATORY",
    )

    status: Mapped[str] = mapped_column(
        Enum(
            "ACTIVE",
            "ARCHIVED",
            name="project_status",
        ),
        nullable=False,
        default="ACTIVE",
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

    owner = relationship(
        "User",
        back_populates="projects",
    )

    agents = relationship(
        "Agent",
        back_populates="project",
        cascade="all, delete-orphan",
    )

    log_sources = relationship(
        "LogSource",
        back_populates="project",
        cascade="all, delete-orphan",
    )

    security_events = relationship(
        "SecurityEvent",
        back_populates="project",
        cascade="all, delete-orphan",
    )

    detection_rules = relationship(
        "DetectionRule",
        back_populates="project",
        cascade="all, delete-orphan",
    )

    alerts = relationship(
        "Alert",
        back_populates="project",
        cascade="all, delete-orphan",
    )