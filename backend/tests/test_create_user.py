import pytest
from src.application.use_cases.create_user import CreateUser, CreateUserInput
from src.domain.entities.user import UserRole


@pytest.mark.asyncio
async def test_create_user_success(user_repo, audit_repo):
    use_case = CreateUser(user_repo, audit_repo)
    result = await use_case.execute(
        CreateUserInput(
            name="João Silva",
            email="joao@navio.com",
            password="senha1234",
            role=UserRole.EDITOR,
            consent_accepted=True,
        )
    )
    assert result.email == "joao@navio.com"
    assert result.role == UserRole.EDITOR
    assert result.id is not None


@pytest.mark.asyncio
async def test_create_user_without_consent_raises(user_repo, audit_repo):
    use_case = CreateUser(user_repo, audit_repo)
    with pytest.raises(ValueError, match="Consentimento LGPD"):
        await use_case.execute(
            CreateUserInput(
                name="Maria",
                email="maria@navio.com",
                password="senha1234",
                role=UserRole.VIEWER,
                consent_accepted=False,
            )
        )


@pytest.mark.asyncio
async def test_create_duplicate_user_raises(user_repo, audit_repo):
    use_case = CreateUser(user_repo, audit_repo)
    input_data = CreateUserInput(
        name="Pedro",
        email="pedro@navio.com",
        password="senha1234",
        role=UserRole.VIEWER,
        consent_accepted=True,
    )
    await use_case.execute(input_data)
    with pytest.raises(ValueError, match="já está cadastrado"):
        await use_case.execute(input_data)
