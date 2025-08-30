from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field
import uuid


# Chat session request schemas
class CreateChatSessionRequest(BaseModel):
    """Request schema for creating a chat session"""
    title: Optional[str] = Field(None, max_length=255)


class UpdateChatSessionRequest(BaseModel):
    """Request schema for updating a chat session"""
    title: Optional[str] = Field(None, max_length=255)


class ChatMessageRequest(BaseModel):
    """Request schema for sending a chat message"""
    message: str = Field(..., min_length=1)
    image_urls: Optional[List[str]] = Field(default_factory=list)


# Chat session response schemas
class ChatSessionResponse(BaseModel):
    """Response schema for chat session data"""
    id: uuid.UUID
    user_id: uuid.UUID
    agent_id: uuid.UUID
    chat_id: uuid.UUID
    title: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ChatSessionListResponse(BaseModel):
    """Response schema for list of chat sessions"""
    sessions: List[ChatSessionResponse]
    total: int


class ChatMessageResponse(BaseModel):
    """Response schema for chat message"""
    response: str
    agent_id: uuid.UUID
    chat_id: uuid.UUID


class ChatMessage(BaseModel):
    """Schema for a chat message in history"""
    content: str
    sender: str  # "user" or "agent"
    timestamp: Optional[datetime] = None
    images: Optional[List[str]] = None


class ChatHistoryResponse(BaseModel):
    """Response schema for chat history"""
    messages: List[ChatMessage]
    total_count: int
    has_more: bool 