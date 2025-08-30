from dataclasses import dataclass
from typing import Optional
from datetime import datetime
import uuid

# Type alias for UUID
UUID = uuid.UUID


@dataclass
class User:
    """Core User entity"""
    id: UUID
    email: str
    hashed_password: str
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None 