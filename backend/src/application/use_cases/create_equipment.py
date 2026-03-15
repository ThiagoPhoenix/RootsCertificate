from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from typing import Optional

from src.domain.entities.equipment import Equipment, EquipmentCategory
from src.domain.entities.audit_log import AuditLog
from src.domain.repositories.equipment_repository import EquipmentRepository
from src.domain.repositories.audit_log_repository import AuditLogRepository


@dataclass
class CreateEquipmentInput:
    name: str
    serial_number: str
    manufacturer: str
    location_onboard: str
    category: EquipmentCategory
    created_by_id: UUID
    ip_address: Optional[str] = None


@dataclass
class CreateEquipmentOutput:
    id: UUID
    name: str
    serial_number: str
    manufacturer: str
    location_onboard: str
    category: EquipmentCategory
    created_at: datetime
    updated_at: datetime


class CreateEquipment:
    def __init__(
        self,
        equipment_repository: EquipmentRepository,
        audit_log_repository: AuditLogRepository,
    ):
        self._equipment_repo = equipment_repository
        self._audit_repo = audit_log_repository

    async def execute(self, input: CreateEquipmentInput) -> CreateEquipmentOutput:
        equipment = Equipment(
            name=input.name,
            serial_number=input.serial_number,
            manufacturer=input.manufacturer,
            location_onboard=input.location_onboard,
            category=input.category,
        )
        saved = await self._equipment_repo.save(equipment)

        await self._audit_repo.save(AuditLog(
            user_id=input.created_by_id,
            action="equipment.create",
            target_type="Equipment",
            target_id=saved.id,
            ip_address=input.ip_address,
        ))

        return CreateEquipmentOutput(
            id=saved.id,
            name=saved.name,
            serial_number=saved.serial_number,
            manufacturer=saved.manufacturer,
            location_onboard=saved.location_onboard,
            category=saved.category,
            created_at=saved.created_at,
            updated_at=saved.updated_at,
        )
