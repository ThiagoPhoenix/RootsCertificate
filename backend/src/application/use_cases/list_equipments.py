from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from typing import Optional, List

from src.domain.entities.equipment import EquipmentCategory
from src.domain.repositories.equipment_repository import EquipmentRepository


@dataclass
class ListEquipmentsInput:
    category: Optional[EquipmentCategory] = None
    location: Optional[str] = None


@dataclass
class EquipmentItem:
    id: UUID
    name: str
    serial_number: str
    manufacturer: str
    location_onboard: str
    category: EquipmentCategory
    created_at: datetime
    updated_at: datetime


class ListEquipments:
    def __init__(self, equipment_repository: EquipmentRepository):
        self._equipment_repo = equipment_repository

    async def execute(self, input: ListEquipmentsInput) -> List[EquipmentItem]:
        equipments = await self._equipment_repo.list_all(
            category=input.category,
            location=input.location,
        )
        return [
            EquipmentItem(
                id=e.id,
                name=e.name,
                serial_number=e.serial_number,
                manufacturer=e.manufacturer,
                location_onboard=e.location_onboard,
                category=e.category,
                created_at=e.created_at,
                updated_at=e.updated_at,
            )
            for e in equipments
        ]
