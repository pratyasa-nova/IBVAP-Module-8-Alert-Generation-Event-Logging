from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel


class IncomingEvent(BaseModel):
    """
    Normalized representation of an event received from an upstream module.

    The original event data is preserved in payload so Module 8 does not
    depend on the internal implementation of other modules.
    """

    event_type: str
    source_event_id: str
    camera_id: str
    timestamp: datetime

    severity: Optional[str] = None
    confidence: Optional[float] = None
    model_version: Optional[str] = None

    payload: Dict[str, Any] = {}