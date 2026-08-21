import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class DetectionRuleCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    description: str | None = None
    rule_type: str
    severity: str
    condition: dict[str, Any]
    threshold: int | None = Field(default=None, ge=1)
    window_seconds: int | None = Field(default=None, ge=1)
    mitre_technique: str | None = Field(default=None, max_length=50)
    is_enabled: bool = True


class DetectionRuleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    description: str | None
    rule_type: str
    severity: str
    condition: dict[str, Any]
    threshold: int | None
    window_seconds: int | None
    mitre_technique: str | None
    is_enabled: bool
    created_at: datetime
    updated_at: datetime