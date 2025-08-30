from typing import Optional
import uuid
from datetime import datetime

from ...core.entities.user import User
from ...core.interfaces.repositories import IUserRepository
from ...core.exceptions.exceptions import UserNotFoundError, UserAlreadyExistsError
from ...infrastructure.auth.password_service import PasswordService


class UserUseCase:
    """User-related business use cases"""
    
    def __init__(self, user_repository: IUserRepository, password_service: PasswordService):
        self.user_repository = user_repository
        self.password_service = password_service
    
    async def create_user(self, email: str, password: str) -> User:
        """Create a new user account"""
        # Check if user already exists
        existing_user = await self.user_repository.get_by_email(email)
        if existing_user:
            raise UserAlreadyExistsError(f"User with email {email} already exists")
        
        # Hash password
        hashed_password = self.password_service.hash_password(password)
        
        # Create user entity
        user = User(
            id=uuid.uuid4(),
            email=email,
            hashed_password=hashed_password,
            is_active=True
        )
        
        # Save to repository
        return await self.user_repository.create(user)
    
    async def get_user_by_id(self, user_id: uuid.UUID) -> User:
        """Get user by ID"""
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User with ID {user_id} not found")
        return user
    
    async def get_user_by_email(self, email: str) -> User:
        """Get user by email"""
        user = await self.user_repository.get_by_email(email)
        if not user:
            raise UserNotFoundError(f"User with email {email} not found")
        return user
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        try:
            user = await self.get_user_by_email(email)
            if self.password_service.verify_password(password, user.hashed_password):
                return user
            return None
        except UserNotFoundError:
            return None
    
    async def update_user_profile(self, user_id: uuid.UUID, email: Optional[str] = None) -> User:
        """Update user profile information"""
        user = await self.get_user_by_id(user_id)
        
        # Check if new email is already taken
        if email and email != user.email:
            existing_user = await self.user_repository.get_by_email(email)
            if existing_user:
                raise UserAlreadyExistsError(f"Email {email} is already taken")
            user.email = email
        
        return await self.user_repository.update(user)
    
    async def deactivate_user(self, user_id: uuid.UUID) -> User:
        """Deactivate user account"""
        user = await self.get_user_by_id(user_id)
        user.is_active = False
        return await self.user_repository.update(user)
    
    async def activate_user(self, user_id: uuid.UUID) -> User:
        """Activate user account"""
        user = await self.get_user_by_id(user_id)
        user.is_active = True
        return await self.user_repository.update(user) 