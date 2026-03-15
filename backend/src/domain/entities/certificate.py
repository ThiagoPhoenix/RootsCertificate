from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from uuid import UUID, uuid4


class CertificateStatus(str, Enum):
    VALID = "VALID"
    EXPIRING_SOON = "EXPIRING_SOON"
    EXPIRED = "EXPIRED"


@dataclass
class Certificate:
    equipment_id: UUID
    title: str
    issuer: str
    issued_at: date
    expires_at: date
    file_path: str
    uploaded_by: UUID
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)

    def get_status(self, days_threshold: int = 30) -> CertificateStatus:
        from datetime import date as date_cls
        today = date_cls.today()
        delta = (self.expires_at - today).days
        if delta < 0:
            return CertificateStatus.EXPIRED
        if delta <= days_threshold:
            return CertificateStatus.EXPIRING_SOON
        return CertificateStatus.VALID
