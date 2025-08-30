from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel, Field
import uuid


# Tool request schemas
class CreateToolRequest(BaseModel):
    """Request schema for creating a new MCP tool connection"""
    tool_name: str = Field(..., description="Name of the MCP tool (e.g., 'woocommerce', 'instagram')")
    connection_name: str = Field(..., description="User-defined name for this connection")
    auth_type: str = Field(..., description="Authentication type: 'api_key', 'oauth', 'basic_auth'")
    credentials: Dict[str, Any] = Field(..., description="Tool credentials (will be encrypted)")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional tool configuration")


class UpdateToolRequest(BaseModel):
    """Request schema for updating a MCP tool connection"""
    connection_name: Optional[str] = Field(None, description="User-defined name for this connection")
    credentials: Optional[Dict[str, Any]] = Field(None, description="Updated tool credentials")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Updated tool configuration")
    is_active: Optional[bool] = Field(None, description="Tool activation status")


# Tool response schemas
class ToolResponse(BaseModel):
    """Response schema for MCP tool connection"""
    id: uuid.UUID
    tool_name: str
    connection_name: str
    auth_type: str
    is_active: bool
    expires_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ToolsListResponse(BaseModel):
    """Response schema for listing user's tool connections"""
    tools: List[ToolResponse]
    total: int


class AvailableToolResponse(BaseModel):
    """Response schema for available MCP tools"""
    tool_name: str
    display_name: str
    description: str
    auth_type: str
    required_fields: List[str]
    optional_fields: List[str]
    setup_instructions: str 