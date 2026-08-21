import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models import Project, User
from app.schemas.dashboard import (
    DashboardAlertResponse,
    DashboardSummaryResponse,
    EventTimelineItem,
    TopSourceItem,
)
from app.services.dashboard import (
    get_dashboard_summary,
    get_event_timeline,
    get_recent_alerts,
    get_top_sources,
)


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


def verify_project_access(
    project_id: uuid.UUID,
    db: Session,
    current_user: User,
) -> Project:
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

    return project


@router.get(
    "/projects/{project_id}/summary",
    response_model=DashboardSummaryResponse,
)
def dashboard_summary(
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = verify_project_access(
        project_id,
        db,
        current_user,
    )

    return get_dashboard_summary(
        db=db,
        project_id=project.id,
    )


@router.get(
    "/projects/{project_id}/recent-alerts",
    response_model=list[DashboardAlertResponse],
)
def dashboard_recent_alerts(
    project_id: uuid.UUID,
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = verify_project_access(
        project_id,
        db,
        current_user,
    )

    return get_recent_alerts(
        db=db,
        project_id=project.id,
        limit=limit,
    )


@router.get(
    "/projects/{project_id}/event-timeline",
    response_model=list[EventTimelineItem],
)
def dashboard_event_timeline(
    project_id: uuid.UUID,
    limit: int = Query(default=24, ge=1, le=168),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = verify_project_access(
        project_id,
        db,
        current_user,
    )

    return get_event_timeline(
        db=db,
        project_id=project.id,
        limit=limit,
    )


@router.get(
    "/projects/{project_id}/top-sources",
    response_model=list[TopSourceItem],
)
def dashboard_top_sources(
    project_id: uuid.UUID,
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = verify_project_access(
        project_id,
        db,
        current_user,
    )

    return get_top_sources(
        db=db,
        project_id=project.id,
        limit=limit,
    )