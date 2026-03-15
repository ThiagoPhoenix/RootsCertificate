from fastapi import APIRouter, Depends, HTTPException, Request, status

from src.application.use_cases.authenticate_user import AuthenticateUser, AuthenticateUserInput
from src.infrastructure.config import settings
from src.presentation.schemas.user_schemas import LoginRequest, TokenResponse
from src.presentation.dependencies import get_user_repo, get_audit_repo

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    request: Request,
    user_repo=Depends(get_user_repo),
    audit_repo=Depends(get_audit_repo),
):
    use_case = AuthenticateUser(user_repo, audit_repo)
    try:
        result = await use_case.execute(
            AuthenticateUserInput(
                email=body.email,
                password=body.password,
                secret_key=settings.SECRET_KEY,
                algorithm=settings.ALGORITHM,
                expire_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
                ip_address=request.client.host if request.client else None,
            )
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    return TokenResponse(
        access_token=result.access_token,
        token_type=result.token_type,
        user_id=result.user_id,
        user_name=result.user_name,
        role=result.role,
    )
