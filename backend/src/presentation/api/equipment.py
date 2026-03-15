from fastapi import APIRouter, Depends, HTTPException, Request, status
from typing import List, Optional

from src.application.use_cases.create_equipment import CreateEquipment, CreateEquipmentInput
from src.application.use_cases.list_equipments import ListEquipments, ListEquipmentsInput
from src.domain.entities.user import UserRole
from src.domain.entities.equipment import EquipmentCategory
from src.presentation.schemas.equipment_schemas import CreateEquipmentRequest, EquipmentResponse
from src.presentation.dependencies import (
    get_equipment_repo,
    get_audit_repo,
    get_current_user,
    require_role,
)

router = APIRouter(prefix="/api/equipments", tags=["equipments"])


@router.post(
    "",
    response_model=EquipmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar equipamento (ADMIN ou EDITOR)",
)
async def create_equipment(
    body: CreateEquipmentRequest,
    request: Request,
    current=Depends(require_role(UserRole.ADMIN, UserRole.EDITOR)),
    equipment_repo=Depends(get_equipment_repo),
    audit_repo=Depends(get_audit_repo),
):
    creator_id, _ = current
    use_case = CreateEquipment(equipment_repo, audit_repo)
    try:
        result = await use_case.execute(
            CreateEquipmentInput(
                name=body.name,
                serial_number=body.serial_number,
                manufacturer=body.manufacturer,
                location_onboard=body.location_onboard,
                category=EquipmentCategory(body.category),
                created_by_id=creator_id,
                ip_address=request.client.host if request.client else None,
            )
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return EquipmentResponse(
        id=result.id,
        name=result.name,
        serial_number=result.serial_number,
        manufacturer=result.manufacturer,
        location_onboard=result.location_onboard,
        category=result.category,
        created_at=result.created_at,
        updated_at=result.updated_at,
    )


@router.get(
    "",
    response_model=List[EquipmentResponse],
    summary="Listar equipamentos (todos os perfis)",
)
async def list_equipments(
    category: Optional[EquipmentCategory] = None,
    location: Optional[str] = None,
    current=Depends(get_current_user),
    equipment_repo=Depends(get_equipment_repo),
):
    use_case = ListEquipments(equipment_repo)
    results = await use_case.execute(
        ListEquipmentsInput(category=category, location=location)
    )
    return [
        EquipmentResponse(
            id=r.id,
            name=r.name,
            serial_number=r.serial_number,
            manufacturer=r.manufacturer,
            location_onboard=r.location_onboard,
            category=r.category,
            created_at=r.created_at,
            updated_at=r.updated_at,
        )
        for r in results
    ]
