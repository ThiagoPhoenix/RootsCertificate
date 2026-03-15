from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4


class EquipmentCategory(str, Enum):
    SAFETY = "SAFETY"
    NAVIGATION = "NAVIGATION"
    CLASSIFICATION = "CLASSIFICATION"
    OTHER = "OTHER"


@dataclass
class Equipment:
    name: str
    serial_number: str
    manufacturer: str
    location_onboard: str
    category: EquipmentCategory
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
