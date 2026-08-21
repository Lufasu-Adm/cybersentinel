from fastapi import APIRouter

from app.api.v1.agents import router as agents_router
from app.api.v1.auth import router as auth_router
from app.api.v1.log_sources import router as log_sources_router
from app.api.v1.projects import router as projects_router
from app.api.v1.security_events import router as security_events_router
from app.api.v1.detection_rules import router as detection_rules_router
from app.api.v1.alerts import router as alerts_router
from app.api.v1.dashboard import router as dashboard_router

router = APIRouter()

router.include_router(auth_router)
router.include_router(projects_router)
router.include_router(agents_router)
router.include_router(log_sources_router)
router.include_router(security_events_router)
router.include_router(detection_rules_router)
router.include_router(alerts_router)
router.include_router(dashboard_router)