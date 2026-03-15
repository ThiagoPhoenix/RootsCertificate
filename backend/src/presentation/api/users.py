from fastapi import APIRouter, Depends, HTTPException, Request, status

from src.application.use_cases.create_user import CreateUser, CreateUserInput
from src.domain.entities.user import UserRole
from src.presentation.schemas.user_schemas import CreateUserRequest, UserResponse
from src.presentation.dependencies import (
    get_user_repo,
    get_audit_repo,
    get_current_user,
    require_role,
)

router = APIRouter(prefix="/api/users", tags=["users"])


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Criar usuário (somente ADMIN)",
)
async def create_user(
    body: CreateUserRequest,
    request: Request,
    current=Depends(require_role(UserRole.ADMIN)),
    user_repo=Depends(get_user_repo),
    audit_repo=Depends(get_audit_repo),
):
    creator_id, _ = current
    use_case = CreateUser(user_repo, audit_repo)
    try:
        result = await use_case.execute(
            CreateUserInput(
                name=body.name,
                email=body.email,
                password=body.password,
                role=UserRole(body.role),
                consent_accepted=body.consent_accepted,
                created_by_id=creator_id,
                ip_address=request.client.host if request.client else None,
            )
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return UserResponse(
        id=result.id,
        name=result.name,
        email=result.email,
        role=result.role,
        created_at=result.created_at,
    )


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Auto-registro (cria conta VIEWER com aceite LGPD)",
)
async def self_register(
    body: CreateUserRequest,
    request: Request,
    user_repo=Depends(get_user_repo),
    audit_repo=Depends(get_audit_repo),
):
    use_case = CreateUser(user_repo, audit_repo)
    try:
        result = await use_case.execute(
            CreateUserInput(
                name=body.name,
                email=body.email,
                password=body.password,
                role=UserRole.VIEWER,
                consent_accepted=body.consent_accepted,
                ip_address=request.client.host if request.client else None,
            )
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return UserResponse(
        id=result.id,
        name=result.name,
        email=result.email,
        role=result.role,
        created_at=result.created_at,
    )
