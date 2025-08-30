from typing import Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr
import uuid


# User request schemas
class UserCreateRequest(BaseModel):
    """Request schema for creating a user"""
    email: EmailStr
    password: str


class UserUpdateRequest(BaseModel):
    """Request schema for updating user profile"""
    email: Optional[EmailStr] = None


class LoginRequest(BaseModel):
    """Request schema for user login"""
    email: EmailStr
    password: str


# User response schemas
class UserResponse(BaseModel):
    """Response schema for user data"""
    id: uuid.UUID
    email: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    """Response schema for login"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse 