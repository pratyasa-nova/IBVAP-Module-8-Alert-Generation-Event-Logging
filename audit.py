from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.tables import Alert, EventLog, OperatorActionLog


router = APIRouter(
    prefix="/audit",
    tags=["Audit Logs"]
)


@router.get("/events")
def get_event_logs(
    db: Session = Depends(get_db)
):
    """
    Returns all incoming events stored in the audit log.
    """

    events = db.query(EventLog).order_by(
        EventLog.logged_at.desc()
    ).all()

    return events


@router.get("/alerts")
def get_alert_logs(
    db: Session = Depends(get_db)
):
    """
    Returns all alerts created by Module 8.
    """

    alerts = db.query(Alert).order_by(
        Alert.created_at.desc()
    ).all()

    return alerts


@router.get("/operator-actions")
def get_operator_action_logs(
    db: Session = Depends(get_db)
):
    """
    Returns all operator actions performed on alerts.
    """

    actions = db.query(OperatorActionLog).order_by(
        OperatorActionLog.action_at.desc()
    ).all()

    return actions