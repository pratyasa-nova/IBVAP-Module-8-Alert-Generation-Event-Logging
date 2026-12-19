from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class AlertRecord(BaseModel):
    """
    Final alert format owned and published by Module 8.
    """

    alert_id: str
    source_event_type: str
    source_event_id: str

    severity: str
    dedup_group_id: Optional[str] = None

    snapshot_url: Optional[str] = None

    disposition: Optional[str] = None
    disposition_by: Optional[str] = None
    disposition_at: Optional[datetime] = None

    created_at: datetime


class OperatorAction(BaseModel):
    """
    Request model for an operator action on an alert.
    """

    action: str
    actor: str
    details: Optional[str] = None