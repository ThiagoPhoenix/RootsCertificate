from abc import ABC, abstractmethod
from uuid import UUID
from typing import Optional, List
from src.domain.entities.user import User


class UserRepository(ABC):
    @abstractmethod
    async def save(self, user: User) -> User: ...

    @abstractmethod
    async def find_by_id(self, id: UUID) -> Optional[User]: ...

    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[User]: ...

    @abstractmethod
    async def list_all(self) -> List[User]: ...

    @abstractmethod
    async def update(self, user: User) -> User: ...
