from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from datetime import datetime
from src.domain.entities.user import UserRole


class CreateUserRequest(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    email: EmailStr
    password: str = Field(min_length=8)
    role: UserRole = UserRole.VIEWER
    consent_accepted: bool

    model_config = {"use_enum_values": True}


class UserResponse(BaseModel):
    id: UUID
    name: str
    email: str
    role: UserRole
    created_at: datetime

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: UUID
    user_name: str
    role: UserRole
