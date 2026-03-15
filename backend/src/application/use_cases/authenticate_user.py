from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID
from typing import Optional

from jose import jwt
from passlib.context import CryptContext

from src.domain.entities.user import UserRole
from src.domain.entities.audit_log import AuditLog
from src.domain.repositories.user_repository import UserRepository
from src.domain.repositories.audit_log_repository import AuditLogRepository

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@dataclass
class AuthenticateUserInput:
    email: str
    password: str
    secret_key: str
    algorithm: str
    expire_minutes: int
    ip_address: Optional[str] = None


@dataclass
class AuthenticateUserOutput:
    access_token: str
    token_type: str
    user_id: UUID
    user_name: str
    role: UserRole


class AuthenticateUser:
    def __init__(
        self,
        user_repository: UserRepository,
        audit_log_repository: AuditLogRepository,
    ):
        self._user_repo = user_repository
        self._audit_repo = audit_log_repository

    async def execute(self, input: AuthenticateUserInput) -> AuthenticateUserOutput:
        user = await self._user_repo.find_by_email(input.email)
        if not user or not pwd_context.verify(input.password, user.hashed_password):
            raise ValueError("Credenciais inválidas.")

        if not user.is_active:
            raise ValueError("Conta desativada.")

        expire = datetime.utcnow() + timedelta(minutes=input.expire_minutes)
        token = jwt.encode(
            {"sub": str(user.id), "role": user.role.value, "exp": expire},
            input.secret_key,
            algorithm=input.algorithm,
        )

        await self._audit_repo.save(AuditLog(
            user_id=user.id,
            action="user.login",
            target_type="User",
            target_id=user.id,
            ip_address=input.ip_address,
        ))

        return AuthenticateUserOutput(
            access_token=token,
            token_type="bearer",
            user_id=user.id,
            user_name=user.name,
            role=user.role,
        )
