from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field
import uuid


# Agent request schemas
class CreateAgentRequest(BaseModel):
    """Request schema for creating an agent"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    system_prompt: Optional[str] = Field(None, max_length=5000)
    model: str = Field(default="gpt-4o-mini", max_length=50)
    tool_ids: Optional[List[str]] = Field(default_factory=list)


class UpdateAgentRequest(BaseModel):
    """Request schema for updating an agent"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    system_prompt: Optional[str] = Field(None, max_length=5000)
    model: Optional[str] = Field(None, max_length=50)
    tool_ids: Optional[List[str]] = None


class ChatRequest(BaseModel):
    """Request schema for chatting with an agent"""
    message: str = Field(..., min_length=1)
    image_urls: Optional[List[str]] = Field(default_factory=list)


# Agent response schemas
class AgentResponse(BaseModel):
    """Response schema for agent data"""
    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    model: str = "gpt-4o-mini"
    tool_ids: Optional[List[str]] = None  # List of connected tool IDs as strings
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AgentWithToolsResponse(BaseModel):
    """Response schema for agent data with tool details"""
    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    model: str = "gpt-4o-mini"
    tool_ids: Optional[List[str]] = None  # List of connected tool IDs as strings
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    tools: List[dict] = Field(default_factory=list)  # Tool details will be populated

    class Config:
        from_attributes = True


class AgentListResponse(BaseModel):
    """Response schema for agent list"""
    agents: List[AgentResponse]
    total: int


class ChatResponse(BaseModel):
    """Response schema for agent chat"""
    response: str
    agent_id: uuid.UUID


class ChatMessage(BaseModel):
    """Schema for a chat message"""
    content: str
    sender: str  # "user" or "agent"
    timestamp: Optional[datetime] = None
    images: Optional[List[str]] = None


class ChatHistoryResponse(BaseModel):
    """Response schema for chat history"""
    messages: List[ChatMessage]
    total_count: int
    has_more: bool 