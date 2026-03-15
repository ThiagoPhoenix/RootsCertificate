from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.audit_log import AuditLog
from src.domain.repositories.audit_log_repository import AuditLogRepository
from src.infrastructure.database.models import AuditLogModel


class SQLAuditLogRepository(AuditLogRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def save(self, log: AuditLog) -> AuditLog:
        model = AuditLogModel(
            id=log.id,
            user_id=log.user_id,
            action=log.action,
            target_type=log.target_type,
            target_id=log.target_id,
            ip_address=log.ip_address,
            timestamp=log.timestamp,
        )
        self._session.add(model)
        await self._session.commit()
        return log
