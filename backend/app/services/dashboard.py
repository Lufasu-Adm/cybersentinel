from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Alert, SecurityEvent


def get_dashboard_summary(
    db: Session,
    project_id,
) -> dict:
    total_events = (
        db.query(func.count(SecurityEvent.id))
        .filter(SecurityEvent.project_id == project_id)
        .scalar()
        or 0
    )

    open_alerts = (
        db.query(func.count(Alert.id))
        .filter(
            Alert.project_id == project_id,
            Alert.status == "OPEN",
        )
        .scalar()
        or 0
    )

    critical_alerts = (
        db.query(func.count(Alert.id))
        .filter(
            Alert.project_id == project_id,
            Alert.severity == "CRITICAL",
            Alert.status.in_(["OPEN", "ACKNOWLEDGED"]),
        )
        .scalar()
        or 0
    )

    high_alerts = (
        db.query(func.count(Alert.id))
        .filter(
            Alert.project_id == project_id,
            Alert.severity == "HIGH",
            Alert.status.in_(["OPEN", "ACKNOWLEDGED"]),
        )
        .scalar()
        or 0
    )

    return {
        "total_events": total_events,
        "open_alerts": open_alerts,
        "critical_alerts": critical_alerts,
        "high_alerts": high_alerts,
    }


def get_recent_alerts(
    db: Session,
    project_id,
    limit: int = 10,
) -> list[Alert]:
    return (
        db.query(Alert)
        .filter(Alert.project_id == project_id)
        .order_by(Alert.created_at.desc())
        .limit(limit)
        .all()
    )


def get_event_timeline(
    db: Session,
    project_id,
    limit: int = 24,
) -> list[dict]:
    timeline = func.date_trunc(
        "hour",
        SecurityEvent.event_timestamp,
    )

    rows = (
        db.query(
            timeline.label("timestamp"),
            func.count(SecurityEvent.id).label("count"),
        )
        .filter(
            SecurityEvent.project_id == project_id,
        )
        .group_by(timeline)
        .order_by(timeline.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "timestamp": row.timestamp,
            "count": row.count,
        }
        for row in rows
    ]


def get_top_sources(
    db: Session,
    project_id,
    limit: int = 10,
) -> list[dict]:
    rows = (
        db.query(
            SecurityEvent.source_ip.label("source_ip"),
            func.count(SecurityEvent.id).label("count"),
        )
        .filter(
            SecurityEvent.project_id == project_id,
            SecurityEvent.source_ip.is_not(None),
        )
        .group_by(SecurityEvent.source_ip)
        .order_by(
            func.count(SecurityEvent.id).desc()
        )
        .limit(limit)
        .all()
    )

    return [
        {
            "source_ip": str(row.source_ip),
            "count": row.count,
        }
        for row in rows
    ]   