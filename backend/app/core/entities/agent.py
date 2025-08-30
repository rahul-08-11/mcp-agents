from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime
import uuid

# Type alias for UUID
UUID = uuid.UUID


@dataclass 
class Agent:
    """AI Agent entity"""
    id: UUID
    user_id: UUID
    name: str
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    model: str = "gpt-4o-mini"
    tool_ids: Optional[List[str]] = None  # List of connected tool IDs
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None 