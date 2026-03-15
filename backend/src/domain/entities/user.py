from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4
from typing import Optional


class UserRole(str, Enum):
    ADMIN = "ADMIN"
    EDITOR = "EDITOR"
    VIEWER = "VIEWER"


@dataclass
class User:
    name: str
    email: str
    hashed_password: str
    role: UserRole
    id: UUID = field(default_factory=uuid4)
    is_active: bool = True
    consent_accepted_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
