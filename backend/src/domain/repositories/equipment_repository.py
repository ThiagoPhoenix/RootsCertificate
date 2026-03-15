from abc import ABC, abstractmethod
from uuid import UUID
from typing import Optional, List
from src.domain.entities.equipment import Equipment, EquipmentCategory


class EquipmentRepository(ABC):
    @abstractmethod
    async def save(self, equipment: Equipment) -> Equipment: ...

    @abstractmethod
    async def find_by_id(self, id: UUID) -> Optional[Equipment]: ...

    @abstractmethod
    async def list_all(
        self,
        category: Optional[EquipmentCategory] = None,
        location: Optional[str] = None,
    ) -> List[Equipment]: ...

    @abstractmethod
    async def update(self, equipment: Equipment) -> Equipment: ...
