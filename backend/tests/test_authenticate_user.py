import pytest
from src.application.use_cases.create_user import CreateUser, CreateUserInput
from src.application.use_cases.authenticate_user import AuthenticateUser, AuthenticateUserInput
from src.domain.entities.user import UserRole

SECRET = "test-secret-key"
ALGO = "HS256"


@pytest.mark.asyncio
async def test_authenticate_user_success(user_repo, audit_repo):
    create_uc = CreateUser(user_repo, audit_repo)
    await create_uc.execute(
        CreateUserInput(
            name="Capitão",
            email="capitao@navio.com",
            password="senha5678",
            role=UserRole.ADMIN,
            consent_accepted=True,
        )
    )

    auth_uc = AuthenticateUser(user_repo, audit_repo)
    result = await auth_uc.execute(
        AuthenticateUserInput(
            email="capitao@navio.com",
            password="senha5678",
            secret_key=SECRET,
            algorithm=ALGO,
            expire_minutes=60,
        )
    )
    assert result.access_token is not None
    assert result.token_type == "bearer"
    assert result.role == UserRole.ADMIN


@pytest.mark.asyncio
async def test_authenticate_wrong_password_raises(user_repo, audit_repo):
    create_uc = CreateUser(user_repo, audit_repo)
    await create_uc.execute(
        CreateUserInput(
            name="Imediato",
            email="imediato@navio.com",
            password="senha1234",
            role=UserRole.EDITOR,
            consent_accepted=True,
        )
    )

    auth_uc = AuthenticateUser(user_repo, audit_repo)
    with pytest.raises(ValueError, match="Credenciais inválidas"):
        await auth_uc.execute(
            AuthenticateUserInput(
                email="imediato@navio.com",
                password="errada",
                secret_key=SECRET,
                algorithm=ALGO,
                expire_minutes=60,
            )
        )
