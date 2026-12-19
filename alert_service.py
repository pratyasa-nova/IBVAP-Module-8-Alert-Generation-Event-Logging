from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy.orm import Session

from app.database.tables import Alert, EventLog
from app.models.alert import AlertRecord
from app.models.events import IncomingEvent


DEDUP_TIME_WINDOW_SECONDS = 30


def create_alert(
    db: Session,
    event: IncomingEvent,
    logged_event: EventLog,
    severity: str | None = None
) -> AlertRecord:
    """
    Creates and stores an alert based on an incoming event.

    Deduplication rules:
    1. Same source_event_id returns the existing alert.
    2. Events with the same event type and track_id within
       the deduplication time window share a dedup_group_id.
    """

    # ---------------------------------------------
    # Rule 1: Same source event
    # ---------------------------------------------
    existing_alert = db.query(Alert).filter(
        Alert.source_event_id == event.source_event_id
    ).first()

    if existing_alert:
        return AlertRecord(
            alert_id=existing_alert.alert_id,
            source_event_type=existing_alert.source_event_type,
            source_event_id=existing_alert.source_event_id,
            severity=existing_alert.severity,
            dedup_group_id=existing_alert.dedup_group_id,
            snapshot_url=existing_alert.snapshot_url,
            disposition=existing_alert.disposition,
            disposition_by=existing_alert.disposition_by,
            disposition_at=existing_alert.disposition_at,
            created_at=existing_alert.created_at
        )

    # ---------------------------------------------
    # Rule 2: Check for related recent events
    # ---------------------------------------------
    track_id = event.payload.get("track_id")

    dedup_group_id = str(uuid4())

    if track_id:
        time_window_start = (
            event.timestamp
            - timedelta(seconds=DEDUP_TIME_WINDOW_SECONDS)
        )

        time_window_end = (
            event.timestamp
            + timedelta(seconds=DEDUP_TIME_WINDOW_SECONDS)
        )

        recent_events = db.query(EventLog).filter(
            EventLog.event_type == event.event_type,
            EventLog.timestamp >= time_window_start,
            EventLog.timestamp <= time_window_end,
            EventLog.id != logged_event.id
        ).all()

        for recent_event in recent_events:
            recent_track_id = recent_event.payload.get(
                "track_id"
            )

            if recent_track_id == track_id:

                related_alert = db.query(Alert).filter(
                    Alert.event_log_id == recent_event.id
                ).first()

                if (
                    related_alert
                    and related_alert.dedup_group_id
                ):
                    dedup_group_id = (
                        related_alert.dedup_group_id
                    )
                    break

    # ---------------------------------------------
    # Create a new alert
    # ---------------------------------------------
    alert_id = str(uuid4())

    alert_severity = severity or event.severity or "medium"

    alert = Alert(
        alert_id=alert_id,
        event_log_id=logged_event.id,
        source_event_type=event.event_type,
        source_event_id=event.source_event_id,
        severity=alert_severity,
        dedup_group_id=dedup_group_id,
        created_at=datetime.now(timezone.utc)
    )

    db.add(alert)
    db.commit()
    db.refresh(alert)

    return AlertRecord(
        alert_id=alert.alert_id,
        source_event_type=alert.source_event_type,
        source_event_id=alert.source_event_id,
        severity=alert.severity,
        dedup_group_id=alert.dedup_group_id,
        snapshot_url=alert.snapshot_url,
        disposition=alert.disposition,
        disposition_by=alert.disposition_by,
        disposition_at=alert.disposition_at,
        created_at=alert.created_at
    )