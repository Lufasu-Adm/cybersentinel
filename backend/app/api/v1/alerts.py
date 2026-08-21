import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models import Alert, Project, User
from app.schemas.alert import AlertResponse


router = APIRouter(
    prefix="/alerts",
    tags=["Alerts"],
)


@router.get(
    "/projects/{project_id}",
    response_model=list[AlertResponse],
)
def list_alerts(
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
        db.query(Alert)
        .filter(Alert.project_id == project.id)
        .order_by(Alert.last_seen_at.desc())
        .all()
    )


@router.get(
    "/{alert_id}",
    response_model=AlertResponse,
)
def get_alert(
    alert_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    alert = (
        db.query(Alert)
        .join(Project, Alert.project_id == Project.id)
        .filter(
            Alert.id == alert_id,
            Project.owner_id == current_user.id,
        )
        .first()
    )

    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found",
        )

    return alert


@router.patch(
    "/{alert_id}/status",
    response_model=AlertResponse,
)
def update_alert_status(
    alert_id: uuid.UUID,
    new_status: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    allowed_statuses = {
        "OPEN",
        "ACKNOWLEDGED",
        "RESOLVED",
        "FALSE_POSITIVE",
    }

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid alert status",
        )

    alert = (
        db.query(Alert)
        .join(Project, Alert.project_id == Project.id)
        .filter(
            Alert.id == alert_id,
            Project.owner_id == current_user.id,
        )
        .first()
    )

    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found",
        )

    alert.status = new_status

    now = datetime.now().astimezone()

    if new_status == "ACKNOWLEDGED":
        alert.acknowledged_at = now

    if new_status in {"RESOLVED", "FALSE_POSITIVE"}:
        alert.resolved_at = now

    db.commit()
    db.refresh(alert)

    return alert