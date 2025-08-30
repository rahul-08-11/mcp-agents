from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from .base import Base


class UserModel(Base):
    """User database model"""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    tools = relationship("ToolModel", back_populates="user", cascade="all, delete-orphan")
    agents = relationship("AgentModel", back_populates="user", cascade="all, delete-orphan")
    user_agent_chats = relationship("UserAgentChatModel", back_populates="user", cascade="all, delete-orphan")


class ToolModel(Base):
    """MCP Tool connection database model"""
    __tablename__ = "mcp_tools"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    tool_name = Column(String(50), nullable=False)  # e.g., 'woocommerce', 'instagram'
    connection_name = Column(String(255), nullable=False)  # User-defined name for this connection
    auth_type = Column(String(20), nullable=False)  # 'api_key', 'oauth', 'basic_auth'
    credentials = Column(JSONB, nullable=False)  # Encrypted credentials
    tool_metadata = Column(JSONB, nullable=True)  # Additional tool configuration
    is_active = Column(Boolean, default=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)  # For token expiration
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("UserModel", back_populates="tools")

    # Indexes
    __table_args__ = (
        Index('idx_mcp_tools_user_id', 'user_id'),
        Index('idx_mcp_tools_tool_name', 'tool_name'),
        Index('idx_mcp_tools_active', 'is_active'),
        Index('idx_mcp_tools_connection_name', 'connection_name'),
    )


class AgentModel(Base):
    """AI Agent database model"""
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(String(500), nullable=True)
    system_prompt = Column(String(3000), nullable=True)
    model = Column(String(50), default="gpt-4o-mini", nullable=False)
    tool_ids = Column(JSONB, nullable=True)  # List of connected tool IDs
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("UserModel", back_populates="agents")
    user_agent_chats = relationship("UserAgentChatModel", back_populates="agent")

    # Indexes
    __table_args__ = (
        Index('idx_agents_user_id', 'user_id'),
        Index('idx_agents_active', 'is_active'),
        Index('idx_agents_model', 'model'),
    ) 

class UserAgentChatModel(Base):
    """User-Agent chat database model"""
    __tablename__ = "user_agent_chats"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False)
    chat_id = Column(UUID(as_uuid=True), nullable=False)
    title = Column(String(255), nullable=True)  # Optional title for the chat session
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("UserModel", back_populates="user_agent_chats")
    agent = relationship("AgentModel", back_populates="user_agent_chats")

    # Indexes
    __table_args__ = (
        Index('idx_user_agent_chats_user_id', 'user_id'),
        Index('idx_user_agent_chats_agent_id', 'agent_id'),
        Index('idx_user_agent_chats_chat_id', 'chat_id'),
        Index('idx_user_agent_chats_user_agent', 'user_id', 'agent_id'),
    )