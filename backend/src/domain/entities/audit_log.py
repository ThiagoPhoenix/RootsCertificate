from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional


@dataclass
class AuditLog:
    user_id: UUID
    action: str
    target_type: str
    id: UUID = field(default_factory=uuid4)
    target_id: Optional[UUID] = None
    ip_address: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)
