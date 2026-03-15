from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from typing import Optional

from passlib.context import CryptContext

from src.domain.entities.user import User, UserRole
from src.domain.entities.audit_log import AuditLog
from src.domain.repositories.user_repository import UserRepository
from src.domain.repositories.audit_log_repository import AuditLogRepository

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@dataclass
class CreateUserInput:
    name: str
    email: str
    password: str
    role: UserRole
    consent_accepted: bool
    created_by_id: Optional[UUID] = None
    ip_address: Optional[str] = None


@dataclass
class CreateUserOutput:
    id: UUID
    name: str
    email: str
    role: UserRole
    created_at: datetime


class CreateUser:
    def __init__(
        self,
        user_repository: UserRepository,
        audit_log_repository: AuditLogRepository,
    ):
        self._user_repo = user_repository
        self._audit_repo = audit_log_repository

    async def execute(self, input: CreateUserInput) -> CreateUserOutput:
        if not input.consent_accepted:
            raise ValueError("Consentimento LGPD é obrigatório para criar uma conta.")

        existing = await self._user_repo.find_by_email(input.email)
        if existing:
            raise ValueError(f"E-mail {input.email} já está cadastrado.")

        user = User(
            name=input.name,
            email=input.email,
            hashed_password=pwd_context.hash(input.password),
            role=input.role,
            consent_accepted_at=datetime.utcnow(),
        )
        saved = await self._user_repo.save(user)

        actor_id = input.created_by_id or saved.id
        await self._audit_repo.save(AuditLog(
            user_id=actor_id,
            action="user.create",
            target_type="User",
            target_id=saved.id,
            ip_address=input.ip_address,
        ))

        return CreateUserOutput(
            id=saved.id,
            name=saved.name,
            email=saved.email,
            role=saved.role,
            created_at=saved.created_at,
        )
