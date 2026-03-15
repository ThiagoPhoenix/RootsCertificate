import pytest
from src.application.use_cases.create_equipment import CreateEquipment, CreateEquipmentInput
from src.application.use_cases.create_user import CreateUser, CreateUserInput
from src.application.use_cases.list_equipments import ListEquipments, ListEquipmentsInput
from src.domain.entities.equipment import EquipmentCategory
from src.domain.entities.user import UserRole


async def _create_admin(user_repo, audit_repo):
    uc = CreateUser(user_repo, audit_repo)
    return await uc.execute(
        CreateUserInput(
            name="Admin",
            email="admin@navio.com",
            password="senha1234",
            role=UserRole.ADMIN,
            consent_accepted=True,
        )
    )


@pytest.mark.asyncio
async def test_create_equipment_success(equipment_repo, audit_repo, user_repo):
    admin = await _create_admin(user_repo, audit_repo)
    use_case = CreateEquipment(equipment_repo, audit_repo)
    result = await use_case.execute(
        CreateEquipmentInput(
            name="Extintor CO2",
            serial_number="EXT-001",
            manufacturer="Kidde",
            location_onboard="Casa de Máquinas",
            category=EquipmentCategory.SAFETY,
            created_by_id=admin.id,
        )
    )
    assert result.name == "Extintor CO2"
    assert result.category == EquipmentCategory.SAFETY
    assert result.id is not None


@pytest.mark.asyncio
async def test_list_equipments_filter_by_category(equipment_repo, audit_repo, user_repo):
    admin = await _create_admin(user_repo, audit_repo)
    create_uc = CreateEquipment(equipment_repo, audit_repo)

    await create_uc.execute(CreateEquipmentInput(
        name="GPS Furuno", serial_number="GPS-001", manufacturer="Furuno",
        location_onboard="Ponte de Comando", category=EquipmentCategory.NAVIGATION,
        created_by_id=admin.id,
    ))
    await create_uc.execute(CreateEquipmentInput(
        name="Extintor CO2", serial_number="EXT-001", manufacturer="Kidde",
        location_onboard="Casa de Máquinas", category=EquipmentCategory.SAFETY,
        created_by_id=admin.id,
    ))

    list_uc = ListEquipments(equipment_repo)
    results = await list_uc.execute(ListEquipmentsInput(category=EquipmentCategory.NAVIGATION))
    assert len(results) == 1
    assert results[0].name == "GPS Furuno"
