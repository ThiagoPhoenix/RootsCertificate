from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.session import get_session
from src.infrastructure.config import settings
from src.infrastructure.repositories.user_repository_impl import SQLUserRepository
from src.infrastructure.repositories.equipment_repository_impl import SQLEquipmentRepository
from src.infrastructure.repositories.audit_log_repository_impl import SQLAuditLogRepository
from src.domain.entities.user import UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
) -> tuple[UUID, UserRole]:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido ou expirado",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        role: str = payload.get("role")
        if user_id is None or role is None:
            raise credentials_exception
        return UUID(user_id), UserRole(role)
    except JWTError:
        raise credentials_exception


def require_role(*roles: UserRole):
    async def checker(
        current: tuple[UUID, UserRole] = Depends(get_current_user),
    ) -> tuple[UUID, UserRole]:
        user_id, role = current
        if role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permissão insuficiente",
            )
        return user_id, role
    return checker


def get_user_repo(session: AsyncSession = Depends(get_session)) -> SQLUserRepository:
    return SQLUserRepository(session)


def get_equipment_repo(session: AsyncSession = Depends(get_session)) -> SQLEquipmentRepository:
    return SQLEquipmentRepository(session)


def get_audit_repo(session: AsyncSession = Depends(get_session)) -> SQLAuditLogRepository:
    return SQLAuditLogRepository(session)
