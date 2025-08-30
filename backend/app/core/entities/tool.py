from dataclasses import dataclass
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum
import uuid

# Type alias for UUID
UUID = uuid.UUID


class AuthType(str, Enum):
    """Authentication types supported by MCP tools"""
    API_KEY = "api_key"
    OAUTH = "oauth"
    BASIC_AUTH = "basic_auth"


@dataclass
class Tool:
    """MCP Tool connection entity"""
    id: UUID
    user_id: UUID
    tool_name: str  # e.g., 'woocommerce', 'instagram', 'postgresql'
    connection_name: str  # User-defined name for this connection
    auth_type: AuthType
    credentials: Dict[str, Any]  # Encrypted storage of API keys, tokens, etc.
    tool_metadata: Optional[Dict[str, Any]] = None  # Additional tool configuration
    is_active: bool = True
    expires_at: Optional[datetime] = None  # For token expiration tracking
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


@dataclass
class AvailableTool:
    """Available MCP tool definition"""
    tool_name: str
    display_name: str
    description: str
    auth_type: AuthType
    required_fields: List[str]
    optional_fields: List[str] = None
    setup_instructions: str = ""
    
    def __post_init__(self):
        if self.optional_fields is None:
            self.optional_fields = [] 