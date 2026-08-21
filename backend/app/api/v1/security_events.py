import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.services.detection_engine import evaluate_event

from app.api.deps import get_current_user, get_db
from app.models import (
    Agent,
    LogSource,
    Project,
    SecurityEvent,
    User,
)
from app.schemas.security_event import (
    SecurityEventCreate,
    SecurityEventResponse,
)


router = APIRouter(
    prefix="/security-events",
    tags=["Security Events"],
)


@router.post(
    "",
    response_model=SecurityEventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_security_event(
    payload: SecurityEventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    log_source = (
        db.query(LogSource)
        .join(Agent, LogSource.agent_id == Agent.id)
        .join(Project, Agent.project_id == Project.id)
        .filter(
            LogSource.id == payload.log_source_id,
            Project.owner_id == current_user.id,
        )
        .first()
    )

    if log_source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Log source not found",
        )

    event = SecurityEvent(
        project_id=log_source.project_id,
        agent_id=log_source.agent_id,
        log_source_id=log_source.id,
        event_timestamp=payload.event_timestamp,
        event_type=payload.event_type,
        severity=payload.severity,
        source_ip=payload.source_ip,
        source_port=payload.source_port,
        destination_ip=payload.destination_ip,
        destination_port=payload.destination_port,
        protocol=payload.protocol,
        username=payload.username,
        hostname=payload.hostname,
        message=payload.message,
        raw_log=payload.raw_log,
        parsed_data=payload.parsed_data,
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    evaluate_event(
    db,
    event,
)
    
    return event


@router.get(
    "/log-sources/{log_source_id}",
    response_model=list[SecurityEventResponse],
)
def list_security_events(
    log_source_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    log_source = (
        db.query(LogSource)
        .join(Agent, LogSource.agent_id == Agent.id)
        .join(Project, Agent.project_id == Project.id)
        .filter(
            LogSource.id == log_source_id,
            Project.owner_id == current_user.id,
        )
        .first()
    )

    if log_source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Log source not found",
        )

    return (
        db.query(SecurityEvent)
        .filter(SecurityEvent.log_source_id == log_source.id)
        .order_by(SecurityEvent.event_timestamp.desc())
        .all()
    )


@router.get(
    "/{event_id}",
    response_model=SecurityEventResponse,
)
def get_security_event(
    event_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event = (
        db.query(SecurityEvent)
        .join(
            LogSource,
            SecurityEvent.log_source_id == LogSource.id,
        )
        .join(
            Agent,
            LogSource.agent_id == Agent.id,
        )
        .join(
            Project,
            Agent.project_id == Project.id,
        )
        .filter(
            SecurityEvent.id == event_id,
            Project.owner_id == current_user.id,
        )
        .first()
    )

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Security event not found",
        )

    return event