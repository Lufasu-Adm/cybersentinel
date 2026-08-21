import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models import Agent, Project, User
from app.schemas.agent import AgentCreate, AgentResponse


router = APIRouter(
    prefix="/agents",
    tags=["Agents"],
)


@router.post(
    "/projects/{project_id}",
    response_model=AgentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_agent(
    project_id: uuid.UUID,
    payload: AgentCreate,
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

    agent = Agent(
        project_id=project.id,
        name=payload.name,
        hostname=payload.hostname,
        os=payload.os,
        agent_version=payload.agent_version,
        ip_address=payload.ip_address,
    )

    db.add(agent)
    db.commit()
    db.refresh(agent)

    return agent


@router.get(
    "/projects/{project_id}",
    response_model=list[AgentResponse],
)
def list_agents(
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
        db.query(Agent)
        .filter(Agent.project_id == project.id)
        .all()
    )


@router.get(
    "/{agent_id}",
    response_model=AgentResponse,
)
def get_agent(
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

    return agent