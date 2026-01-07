from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from ..models.user import UserRole, PlanType

class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    name: str = Field(min_length=1, max_length=100)
    language_preference: str = 'en'

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    language_preference: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'
    user: dict
    refresh_token: Optional[str] = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    name: str
    role: UserRole
    plan_type: PlanType
    language_preference: str
    features_enabled: List[str]
    limits: dict
