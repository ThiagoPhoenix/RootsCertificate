from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional
from src.domain.entities.equipment import EquipmentCategory


class CreateEquipmentRequest(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    serial_number: str = Field(min_length=1, max_length=100)
    manufacturer: str = Field(min_length=2, max_length=255)
    location_onboard: str = Field(min_length=2, max_length=255)
    category: EquipmentCategory

    model_config = {"use_enum_values": True}


class EquipmentResponse(BaseModel):
    id: UUID
    name: str
    serial_number: str
    manufacturer: str
    location_onboard: str
    category: EquipmentCategory
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
