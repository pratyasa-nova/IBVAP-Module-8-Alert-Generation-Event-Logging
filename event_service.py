from sqlalchemy.orm import Session

from app.database.tables import EventLog
from app.models.events import IncomingEvent


def log_event(db: Session, event: IncomingEvent) -> EventLog:
    """
    Stores an incoming event in the event_logs table.
    """

    event_log = EventLog(
        event_type=event.event_type,
        source_event_id=event.source_event_id,
        camera_id=event.camera_id,
        timestamp=event.timestamp,
        severity=event.severity,
        confidence=event.confidence,
        model_version=event.model_version,
        payload=event.payload
    )

    db.add(event_log)
    db.commit()
    db.refresh(event_log)

    return event_log