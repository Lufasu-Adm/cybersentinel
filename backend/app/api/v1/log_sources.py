import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models import Agent, LogSource, Project, User
from app.schemas.log_source import (
    LogSourceCreate,
    LogSourceResponse,
)


router = APIRouter(
    prefix="/log-sources",
    tags=["Log Sources"],
)


@router.post(
    "/agents/{agent_id}",
    response_model=LogSourceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_log_source(
    agent_id: uuid.UUID,
    payload: LogSourceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    agent = (
        db.query(Agent)
        .join(Project, Agent.project_id == Project.id)
        .filter(
            Agent.id == agent_id,
            Project.owner_id == current_user.id,
        )
        .first()
    )

    if agent is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    log_source = LogSource(
        project_id=agent.project_id,
        agent_id=agent.id,
        name=payload.name,
        source_type=payload.source_type,
        path=payload.path,
        format=payload.format,
        status=payload.status,
    )

    db.add(log_source)
    db.commit()
    db.refresh(log_source)

    return log_source


@router.get(
    "/agents/{agent_id}",
    response_model=list[LogSourceResponse],
)
def list_log_sources(
    agent_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    agent = (
        db.query(Agent)
        .join(Project, Agent.project_id == Project.id)
        .filter(
            Agent.id == agent_id,
            Project.owner_id == current_user.id,
        )
        .first()
    )

    if agent is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    return (
        db.query(LogSource)
        .filter(LogSource.agent_id == agent.id)
        .all()
    )


@router.get(
    "/{log_source_id}",
    response_model=LogSourceResponse,
)
def get_log_source(
    log_source_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    log_source = (
        db.query(LogSource)
        .join(
            Agent,
            LogSource.agent_id == Agent.id,
        )
        .join(
            Project,
            Agent.project_id == Project.id,
        )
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

    return log_source