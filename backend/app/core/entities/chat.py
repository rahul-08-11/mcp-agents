from dataclasses import dataclass
from typing import Optional
from datetime import datetime
import uuid

# Type alias for UUID
UUID = uuid.UUID


@dataclass
class UserAgentChat:
    """User-Agent chat session entity"""
    id: UUID
    user_id: UUID
    agent_id: UUID
    chat_id: UUID  # Unique identifier for this chat session
    title: Optional[str] = None  # Optional title for the chat session
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None 