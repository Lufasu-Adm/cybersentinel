import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models import DetectionRule, Project, User
from app.schemas.detection_rule import (
    DetectionRuleCreate,
    DetectionRuleResponse,
)


router = APIRouter(
    prefix="/detection-rules",
    tags=["Detection Rules"],
)


@router.post(
    "/projects/{project_id}",
    response_model=DetectionRuleResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_detection_rule(
    project_id: uuid.UUID,
    payload: DetectionRuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = (
        db.query(Project)
        .filter(
            Project.id == project_id,
            Project.owner_id == current_user.id,
        )
        .first()
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    rule = DetectionRule(
        project_id=project.id,
        name=payload.name,
        description=payload.description,
        rule_type=payload.rule_type,
        severity=payload.severity,
        condition=payload.condition,
        threshold=payload.threshold,
        window_seconds=payload.window_seconds,
        mitre_technique=payload.mitre_technique,
        is_enabled=payload.is_enabled,
    )

    db.add(rule)
    db.commit()
    db.refresh(rule)

    return rule


@router.get(
    "/projects/{project_id}",
    response_model=list[DetectionRuleResponse],
)
def list_detection_rules(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = (
        db.query(Project)
        .filter(
            Project.id == project_id,
            Project.owner_id == current_user.id,
        )
        .first()
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    return (
        db.query(DetectionRule)
        .filter(DetectionRule.project_id == project.id)
        .order_by(DetectionRule.created_at.desc())
        .all()
    )


@router.get(
    "/{rule_id}",
    response_model=DetectionRuleResponse,
)
def get_detection_rule(
    rule_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rule = (
        db.query(DetectionRule)
        .join(Project, DetectionRule.project_id == Project.id)
        .filter(
            DetectionRule.id == rule_id,
            Project.owner_id == current_user.id,
        )
        .first()
    )

    if rule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Detection rule not found",
        )

    return rule