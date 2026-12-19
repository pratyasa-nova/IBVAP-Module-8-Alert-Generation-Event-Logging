from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class EventLog(Base):
    """
    Stores every incoming event received by Module 8.

    This supports the audit requirement that detections, matches,
    and alerts can be traced and reviewed later.
    """

    __tablename__ = "event_logs"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    event_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    source_event_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    camera_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    severity: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    model_version: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    payload: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )

    logged_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


class Alert(Base):
    """
    Stores the final alert_record owned by Module 8.
    """

    __tablename__ = "alerts"

    alert_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    event_log_id: Mapped[int] = mapped_column(
    Integer,
    nullable=False
    )

    source_event_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    source_event_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    severity: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    dedup_group_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    snapshot_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    disposition: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    disposition_by: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    disposition_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )


class OperatorActionLog(Base):
    """
    Stores every operator action performed on an alert.

    This creates an audit trail for acknowledgment,
    confirmation, and dismissal actions.
    """

    __tablename__ = "operator_action_logs"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    alert_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    action: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    actor: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    action_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    details: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )