from uuid import UUID
from typing import Optional, List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.domain.entities.equipment import Equipment, EquipmentCategory
from src.domain.repositories.equipment_repository import EquipmentRepository
from src.infrastructure.database.models import EquipmentModel


class SQLEquipmentRepository(EquipmentRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    def _to_entity(self, model: EquipmentModel) -> Equipment:
        return Equipment(
            id=model.id,
            name=model.name,
            serial_number=model.serial_number,
            manufacturer=model.manufacturer,
            location_onboard=model.location_onboard,
            category=EquipmentCategory(model.category),
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    async def save(self, equipment: Equipment) -> Equipment:
        model = EquipmentModel(
            id=equipment.id,
            name=equipment.name,
            serial_number=equipment.serial_number,
            manufacturer=equipment.manufacturer,
            location_onboard=equipment.location_onboard,
            category=equipment.category.value,
            created_at=equipment.created_at,
            updated_at=equipment.updated_at,
        )
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def find_by_id(self, id: UUID) -> Optional[Equipment]:
        result = await self._session.execute(
            select(EquipmentModel).where(EquipmentModel.id == id)
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def list_all(
        self,
        category: Optional[EquipmentCategory] = None,
        location: Optional[str] = None,
    ) -> List[Equipment]:
        query = select(EquipmentModel)
        if category:
            query = query.where(EquipmentModel.category == category.value)
        if location:
            query = query.where(EquipmentModel.location_onboard.ilike(f"%{location}%"))
        result = await self._session.execute(query)
        return [self._to_entity(m) for m in result.scalars().all()]

    async def update(self, equipment: Equipment) -> Equipment:
        result = await self._session.execute(
            select(EquipmentModel).where(EquipmentModel.id == equipment.id)
        )
        model = result.scalar_one_or_none()
        if not model:
            raise ValueError(f"Equipment {equipment.id} not found")
        model.name = equipment.name
        model.serial_number = equipment.serial_number
        model.manufacturer = equipment.manufacturer
        model.location_onboard = equipment.location_onboard
        model.category = equipment.category.value
        model.updated_at = equipment.updated_at
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)
