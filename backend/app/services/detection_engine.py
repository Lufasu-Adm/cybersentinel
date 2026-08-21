from datetime import timedelta

from sqlalchemy.orm import Session

from app.models import Alert, DetectionRule, SecurityEvent


def event_matches_rule(
    event: SecurityEvent,
    rule: DetectionRule,
) -> bool:
    condition = rule.condition or {}

    # Match event type
    if condition.get("event_type"):
        if event.event_type != condition["event_type"]:
            return False

    # Match protocol
    if condition.get("protocol"):
        if event.protocol != condition["protocol"]:
            return False

    # Match authentication result
    if condition.get("authentication_result"):
        parsed_data = event.parsed_data or {}

        if (
            parsed_data.get("authentication_result")
            != condition["authentication_result"]
        ):
            return False

    # Match text pattern
    patterns = condition.get("patterns")

    if patterns:
        searchable_text = " ".join(
            value
            for value in [
                event.message,
                event.raw_log,
            ]
            if value
        ).lower()

        if not any(
            pattern.lower() in searchable_text
            for pattern in patterns
        ):
            return False

    return True


def evaluate_pattern_rule(
    db: Session,
    event: SecurityEvent,
    rule: DetectionRule,
) -> Alert | None:
    if not rule.is_enabled:
        return None

    if rule.rule_type != "PATTERN":
        return None

    if not event_matches_rule(event, rule):
        return None

    existing_alert = (
        db.query(Alert)
        .filter(
            Alert.rule_id == rule.id,
            Alert.project_id == event.project_id,
            Alert.status.in_(
                ["OPEN", "ACKNOWLEDGED"]
            ),
        )
        .order_by(Alert.last_seen_at.desc())
        .first()
    )

    if existing_alert:
        existing_alert.last_seen_at = event.event_timestamp
        existing_alert.occurrence_count += 1

        db.commit()
        db.refresh(existing_alert)

        return existing_alert

    alert = Alert(
        project_id=event.project_id,
        rule_id=rule.id,
        event_id=event.id,
        title=rule.name,
        description=rule.description,
        severity=rule.severity,
        status="OPEN",
        source_ip=event.source_ip,
        destination_ip=event.destination_ip,
        first_seen_at=event.event_timestamp,
        last_seen_at=event.event_timestamp,
        occurrence_count=1,
    )

    db.add(alert)
    db.commit()
    db.refresh(alert)

    return alert


def evaluate_threshold_rule(
    db: Session,
    event: SecurityEvent,
    rule: DetectionRule,
) -> Alert | None:
    if not rule.is_enabled:
        return None

    if rule.rule_type != "THRESHOLD":
        return None

    if not event_matches_rule(event, rule):
        return None

    if not rule.threshold or not rule.window_seconds:
        return None

    start_time = event.event_timestamp - timedelta(
        seconds=rule.window_seconds
    )

    events_query = (
        db.query(SecurityEvent)
        .filter(
            SecurityEvent.project_id == event.project_id,
            SecurityEvent.event_timestamp >= start_time,
            SecurityEvent.event_timestamp <= event.event_timestamp,
        )
    )

    condition = rule.condition or {}
    group_by = condition.get("group_by")
    unique_field = condition.get("unique_field")

    if group_by == "source_ip":
        if event.source_ip is None:
            return None

        events_query = events_query.filter(
            SecurityEvent.source_ip == event.source_ip
        )

    matching_events = [
        candidate
        for candidate in events_query.all()
        if event_matches_rule(candidate, rule)
    ]

    if unique_field == "destination_port":
        unique_values = {
            candidate.destination_port
            for candidate in matching_events
            if candidate.destination_port is not None
        }

        occurrence_count = len(unique_values)
    else:
        occurrence_count = len(matching_events)

    if occurrence_count < rule.threshold:
        return None

    existing_alert = (
        db.query(Alert)
        .filter(
            Alert.rule_id == rule.id,
            Alert.project_id == event.project_id,
            Alert.status.in_(
                ["OPEN", "ACKNOWLEDGED"]
            ),
        )
        .order_by(Alert.last_seen_at.desc())
        .first()
    )

    if existing_alert:
        existing_alert.last_seen_at = event.event_timestamp
        existing_alert.occurrence_count = occurrence_count

        db.commit()
        db.refresh(existing_alert)

        return existing_alert

    alert = Alert(
        project_id=event.project_id,
        rule_id=rule.id,
        event_id=event.id,
        title=rule.name,
        description=rule.description,
        severity=rule.severity,
        status="OPEN",
        source_ip=event.source_ip,
        destination_ip=event.destination_ip,
        first_seen_at=matching_events[0].event_timestamp,
        last_seen_at=event.event_timestamp,
        occurrence_count=occurrence_count,
    )

    db.add(alert)
    db.commit()
    db.refresh(alert)

    return alert


def evaluate_event(
    db: Session,
    event: SecurityEvent,
) -> list[Alert]:
    rules = (
        db.query(DetectionRule)
        .filter(
            DetectionRule.project_id == event.project_id,
            DetectionRule.is_enabled.is_(True),
        )
        .all()
    )

    alerts: list[Alert] = []

    for rule in rules:
        if rule.rule_type == "PATTERN":
            alert = evaluate_pattern_rule(
                db,
                event,
                rule,
            )
        elif rule.rule_type == "THRESHOLD":
            alert = evaluate_threshold_rule(
                db,
                event,
                rule,
            )
        else:
            alert = None

        if alert is not None:
            alerts.append(alert)

    return alerts