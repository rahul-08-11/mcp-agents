from typing import List
import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Form
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from ...schemas.user_schemas import (
    UserCreateRequest, 
    UserResponse, 
    UserUpdateRequest,
    LoginRequest,
    LoginResponse
)
from ....application.use_cases.user_use_cases import UserUseCase
from ....infrastructure.database.repositories import UserRepository
from ....infrastructure.auth.password_service import PasswordService
from ....infrastructure.auth.jwt_service import JWTService
from ....infrastructure.database.database import get_async_session
from ....core.exceptions.exceptions import UserNotFoundError, UserAlreadyExistsError
from ....presentation.middleware.auth import get_current_user_id


router = APIRouter(prefix="/users", tags=["users"])


async def get_user_use_case(session: AsyncSession = Depends(get_async_session)) -> UserUseCase:
    """Dependency to get user use case"""
    user_repository = UserRepository(session)
    password_service = PasswordService()
    return UserUseCase(user_repository, password_service)


@router.post("/", response_model=LoginResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    request: UserCreateRequest,
    user_use_case: UserUseCase = Depends(get_user_use_case)
):
    """Create a new user account and return access token"""
    try:
        user = await user_use_case.create_user(
            email=request.email,
            password=request.password
        )
        
        # Generate JWT token for immediate login
        jwt_service = JWTService()
        access_token = jwt_service.create_access_token(data={"sub": str(user.id)})
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.model_validate(user)
        )
    except UserAlreadyExistsError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/token", response_model=LoginResponse)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    user_use_case: UserUseCase = Depends(get_user_use_case)
):
    """Login user with form data and return access token"""
    try:
        user = await user_use_case.authenticate_user(
            email=form_data.username,  # OAuth2 uses 'username' field for email
            password=form_data.password
        )
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Generate JWT token
        jwt_service = JWTService()
        access_token = jwt_service.create_access_token(data={"sub": str(user.id)})
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.model_validate(user)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    user_use_case: UserUseCase = Depends(get_user_use_case)
):
    """Get current user information"""
    try:
        user = await user_use_case.get_user_by_id(current_user_id)
        return UserResponse.model_validate(user)
    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )


@router.put("/me", response_model=UserResponse)
async def update_profile(
    request: UserUpdateRequest,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    user_use_case: UserUseCase = Depends(get_user_use_case)
):
    """Update current user profile"""
    try:
        user = await user_use_case.update_user_profile(
            user_id=current_user_id,
            email=request.email
        )
        return UserResponse.model_validate(user)
    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    except UserAlreadyExistsError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        ) 