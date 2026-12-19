from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import case
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.tables import Alert, OperatorActionLog
from app.models.alert import OperatorAction


router = APIRouter(
    prefix="/alerts",
    tags=["Alerts"]
)


@router.get("/")
def get_alerts(
    severity: str | None = None,
    disposition: str | None = None,
    db: Session = Depends(get_db)
):
    """
    Get alerts with optional filtering.
    Critical alerts appear first.
    """

    query = db.query(Alert)

    if severity:
        query = query.filter(
            Alert.severity == severity
        )

    if disposition:
        query = query.filter(
            Alert.disposition == disposition
        )

    severity_priority = case(
        (Alert.severity == "critical", 4),
        (Alert.severity == "high", 3),
        (Alert.severity == "medium", 2),
        (Alert.severity == "low", 1),
        else_=0
    )

    alerts = query.order_by(
        severity_priority.desc(),
        Alert.created_at.desc()
    ).all()

    return alerts


@router.get("/{alert_id}")
def get_alert_by_id(
    alert_id: str,
    db: Session = Depends(get_db)
):
    """
    Get one alert using its alert ID.
    """

    alert = db.query(Alert).filter(
        Alert.alert_id == alert_id
    ).first()

    if alert is None:
        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    return alert

@router.post("/{alert_id}/action")
def perform_operator_action(
    alert_id: str,
    operator_action: OperatorAction,
    db: Session = Depends(get_db)
):
    """
    Perform an operator action on an alert.
    """

    alert = db.query(Alert).filter(
        Alert.alert_id == alert_id
    ).first()

    if alert is None:
        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    valid_actions = [
        "acknowledge",
        "confirm",
        "dismiss"
    ]

    if operator_action.action not in valid_actions:
        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid action. Use: acknowledge, "
                "confirm, or dismiss."
            )
        )

    alert.disposition = operator_action.action
    alert.disposition_by = operator_action.actor
    alert.disposition_at = datetime.now(timezone.utc)

    action_log = OperatorActionLog(
        alert_id=alert_id,
        action=operator_action.action,
        actor=operator_action.actor,
        details=operator_action.details
    )

    db.add(action_log)
    db.commit()
    db.refresh(alert)

    return {
        "message": "Operator action recorded successfully",
        "alert_id": alert.alert_id,
        "action": operator_action.action,
        "actor": operator_action.actor,
        "disposition_at": alert.disposition_at
    }


@router.get("/{alert_id}/actions")
def get_operator_actions(
    alert_id: str,
    db: Session = Depends(get_db)
):
    """
    Get the audit trail of all operator actions
    performed on a specific alert.
    """

    alert = db.query(Alert).filter(
        Alert.alert_id == alert_id
    ).first()

    if alert is None:
        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    actions = db.query(OperatorActionLog).filter(
        OperatorActionLog.alert_id == alert_id
    ).order_by(
        OperatorActionLog.action_at.desc()
    ).all()

    return actions