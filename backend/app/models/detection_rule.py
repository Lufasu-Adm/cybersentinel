import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class DetectionRule(Base):
    __tablename__ = "detection_rules"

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

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    rule_type: Mapped[str] = mapped_column(
        Enum(
            "THRESHOLD",
            "PATTERN",
            "SIGNATURE",
            "ANOMALY",
            name="detection_rule_type",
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
            name="rule_severity",
        ),
        nullable=False,
        default="MEDIUM",
    )

    condition: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
    )

    threshold: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    window_seconds: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    mitre_technique: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    is_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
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
        back_populates="detection_rules",
    )

    alerts = relationship(
        "Alert",
        back_populates="rule",
        cascade="all, delete-orphan",
    )