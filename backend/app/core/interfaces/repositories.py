from abc import ABC, abstractmethod
from typing import List, Optional
import uuid

from ..entities.user import User
from ..entities.tool import Tool
from ..entities.agent import Agent
from ..entities.chat import UserAgentChat


class IUserRepository(ABC):
    """Abstract user repository interface"""
    
    @abstractmethod
    async def create(self, user: User) -> User:
        """Create a new user"""
        pass
    
    @abstractmethod
    async def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        """Get user by ID"""
        pass
    
    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        pass
    
    @abstractmethod
    async def update(self, user: User) -> User:
        """Update user"""
        pass
    
    @abstractmethod
    async def delete(self, user_id: uuid.UUID) -> bool:
        """Delete user"""
        pass


class IToolRepository(ABC):
    """Abstract tool repository interface"""
    
    @abstractmethod
    async def create(self, tool: Tool) -> Tool:
        """Create a new tool connection"""
        pass
    
    @abstractmethod
    async def get_by_id(self, tool_id: uuid.UUID) -> Optional[Tool]:
        """Get tool by ID"""
        pass
    
    @abstractmethod
    async def get_by_user_id(self, user_id: uuid.UUID) -> List[Tool]:
        """Get all tools for a user"""
        pass
    
    @abstractmethod
    async def get_by_user_and_tool_name(self, user_id: uuid.UUID, tool_name: str) -> List[Tool]:
        """Get tools by user and tool name"""
        pass
    
    @abstractmethod
    async def update(self, tool: Tool) -> Tool:
        """Update tool"""
        pass
    
    @abstractmethod
    async def delete(self, tool_id: uuid.UUID) -> bool:
        """Delete tool"""
        pass


class IAgentRepository(ABC):
    """Abstract agent repository interface"""
    
    @abstractmethod
    async def create(self, agent: Agent) -> Agent:
        """Create a new agent"""
        pass
    
    @abstractmethod
    async def get_by_id(self, agent_id: uuid.UUID) -> Optional[Agent]:
        """Get agent by ID"""
        pass
    
    @abstractmethod
    async def get_by_user_id(self, user_id: uuid.UUID) -> List[Agent]:
        """Get all agents for a user"""
        pass
    
    @abstractmethod
    async def update(self, agent: Agent) -> Agent:
        """Update agent"""
        pass
    
    @abstractmethod
    async def delete(self, agent_id: uuid.UUID) -> bool:
        """Delete agent"""
        pass


class IUserAgentChatRepository(ABC):
    """User-Agent chat repository interface"""
    
    @abstractmethod
    async def create(self, chat: UserAgentChat) -> UserAgentChat:
        """Create a new chat session"""
        pass
    
    @abstractmethod
    async def get_by_id(self, chat_id: uuid.UUID) -> Optional[UserAgentChat]:
        """Get chat session by ID"""
        pass
    
    @abstractmethod
    async def get_by_chat_id(self, chat_id: uuid.UUID) -> Optional[UserAgentChat]:
        """Get chat session by chat_id"""
        pass
    
    @abstractmethod
    async def get_by_user_and_agent(self, user_id: uuid.UUID, agent_id: uuid.UUID) -> List[UserAgentChat]:
        """Get all chat sessions for a user and agent"""
        pass
    
    @abstractmethod
    async def update(self, chat: UserAgentChat) -> UserAgentChat:
        """Update a chat session"""
        pass
    
    @abstractmethod
    async def delete(self, chat_id: uuid.UUID) -> bool:
        """Delete a chat session"""
        pass 