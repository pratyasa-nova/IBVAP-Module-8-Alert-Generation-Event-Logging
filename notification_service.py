from datetime import datetime, timezone

from app.models.alert import AlertRecord


NOTIFICATION_SEVERITIES = ["high", "critical"]


def send_notification(alert: AlertRecord) -> dict | None:
    """
    Sends a mock external notification for high and critical alerts.

    In the real system, this function can later be connected to:
    - SMS
    - Radio dispatch
    - C2 webhook
    """

    if alert.severity.lower() not in NOTIFICATION_SEVERITIES:
        return None

    notification = {
        "status": "sent",
        "channel": "mock_c2_webhook",
        "alert_id": alert.alert_id,
        "severity": alert.severity,
        "source_event_type": alert.source_event_type,
        "sent_at": datetime.now(timezone.utc).isoformat()
    }

    print("\n========== EXTERNAL NOTIFICATION ==========")
    print(notification)
    print("===========================================\n")

    return notification