from typing import List, Optional
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload

from ...core.interfaces.repositories import IUserRepository, IToolRepository, IAgentRepository, IUserAgentChatRepository
from ...core.entities.user import User
from ...core.entities.tool import Tool, AuthType
from ...core.entities.agent import Agent
from ...core.entities.chat import UserAgentChat
from .models import UserModel, ToolModel, AgentModel, UserAgentChatModel


class UserRepository(IUserRepository):
    """User repository implementation"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, user: User) -> User:
        """Create a new user"""
        db_user = UserModel(
            id=user.id,
            email=user.email,
            hashed_password=user.hashed_password,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
        self.session.add(db_user)
        await self.session.commit()
        await self.session.refresh(db_user)
        return self._to_entity(db_user)
    
    async def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        """Get user by ID"""
        stmt = select(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(stmt)
        db_user = result.scalar_one_or_none()
        return self._to_entity(db_user) if db_user else None
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        stmt = select(UserModel).where(UserModel.email == email)
        result = await self.session.execute(stmt)
        db_user = result.scalar_one_or_none()
        return self._to_entity(db_user) if db_user else None
    
    async def update(self, user: User) -> User:
        """Update user"""
        stmt = update(UserModel).where(UserModel.id == user.id).values(
            email=user.email,
            hashed_password=user.hashed_password,
            is_active=user.is_active,
            updated_at=user.updated_at
        )
        await self.session.execute(stmt)
        await self.session.commit()
        return user
    
    async def delete(self, user_id: uuid.UUID) -> bool:
        """Delete user"""
        stmt = delete(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(stmt)
        await self.session.commit()
        return result.rowcount > 0
    
    def _to_entity(self, db_user: UserModel) -> User:
        """Convert database model to entity"""
        return User(
            id=db_user.id,
            email=db_user.email,
            hashed_password=db_user.hashed_password,
            is_active=db_user.is_active,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at
        )


class ToolRepository(IToolRepository):
    """Tool repository implementation"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, tool: Tool) -> Tool:
        """Create a new tool connection"""
        db_tool = ToolModel(
            id=tool.id,
            user_id=tool.user_id,
            tool_name=tool.tool_name,
            connection_name=tool.connection_name,
            auth_type=tool.auth_type.value,
            credentials=tool.credentials,
            tool_metadata=tool.tool_metadata,
            is_active=tool.is_active,
            expires_at=tool.expires_at,
            created_at=tool.created_at,
            updated_at=tool.updated_at
        )
        self.session.add(db_tool)
        await self.session.commit()
        await self.session.refresh(db_tool)
        return self._to_entity(db_tool)
    
    async def get_by_id(self, tool_id: uuid.UUID) -> Optional[Tool]:
        """Get tool by ID"""
        stmt = select(ToolModel).where(ToolModel.id == tool_id)
        result = await self.session.execute(stmt)
        db_tool = result.scalar_one_or_none()
        return self._to_entity(db_tool) if db_tool else None
    
    async def get_by_user_id(self, user_id: uuid.UUID) -> List[Tool]:
        """Get all tools for a user"""
        stmt = select(ToolModel).where(
            ToolModel.user_id == user_id,
            ToolModel.is_active == True
        )
        result = await self.session.execute(stmt)
        db_tools = result.scalars().all()
        return [self._to_entity(db_tool) for db_tool in db_tools]
    
    async def get_by_user_and_tool_name(self, user_id: uuid.UUID, tool_name: str) -> List[Tool]:
        """Get tools by user and tool name"""
        stmt = select(ToolModel).where(
            ToolModel.user_id == user_id,
            ToolModel.tool_name == tool_name,
            ToolModel.is_active == True
        )
        result = await self.session.execute(stmt)
        db_tools = result.scalars().all()
        return [self._to_entity(db_tool) for db_tool in db_tools]
    
    async def update(self, tool: Tool) -> Tool:
        """Update tool"""
        stmt = update(ToolModel).where(ToolModel.id == tool.id).values(
            tool_name=tool.tool_name,
            connection_name=tool.connection_name,
            auth_type=tool.auth_type.value,
            credentials=tool.credentials,
            tool_metadata=tool.tool_metadata,
            is_active=tool.is_active,
            expires_at=tool.expires_at,
            updated_at=tool.updated_at
        )
        await self.session.execute(stmt)
        await self.session.commit()
        return tool
    
    async def delete(self, tool_id: uuid.UUID) -> bool:
        """Delete tool"""
        stmt = delete(ToolModel).where(ToolModel.id == tool_id)
        result = await self.session.execute(stmt)
        await self.session.commit()
        return result.rowcount > 0
    
    def _to_entity(self, db_tool: ToolModel) -> Tool:
        """Convert database model to entity"""
        return Tool(
            id=db_tool.id,
            user_id=db_tool.user_id,
            tool_name=db_tool.tool_name,
            connection_name=db_tool.connection_name,
            auth_type=AuthType(db_tool.auth_type),
            credentials=db_tool.credentials,
            tool_metadata=db_tool.tool_metadata,
            is_active=db_tool.is_active,
            expires_at=db_tool.expires_at,
            created_at=db_tool.created_at,
            updated_at=db_tool.updated_at
        )


class AgentRepository(IAgentRepository):
    """Agent repository implementation"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, agent: Agent) -> Agent:
        """Create a new agent"""
        db_agent = AgentModel(
            id=agent.id,
            user_id=agent.user_id,
            name=agent.name,
            description=agent.description,
            system_prompt=agent.system_prompt,
            tool_ids=agent.tool_ids,
            is_active=agent.is_active,
            created_at=agent.created_at,
            updated_at=agent.updated_at
        )
        self.session.add(db_agent)
        await self.session.commit()
        await self.session.refresh(db_agent)
        return self._to_entity(db_agent)
    
    async def get_by_id(self, agent_id: uuid.UUID) -> Optional[Agent]:
        """Get agent by ID"""
        stmt = select(AgentModel).where(AgentModel.id == agent_id)
        result = await self.session.execute(stmt)
        db_agent = result.scalar_one_or_none()
        return self._to_entity(db_agent) if db_agent else None
    
    async def get_by_user_id(self, user_id: uuid.UUID) -> List[Agent]:
        """Get all agents for a user"""
        stmt = select(AgentModel).where(
            AgentModel.user_id == user_id,
            AgentModel.is_active == True
        )
        result = await self.session.execute(stmt)
        db_agents = result.scalars().all()
        return [self._to_entity(db_agent) for db_agent in db_agents]
    
    async def update(self, agent: Agent) -> Agent:
        """Update agent"""
        stmt = update(AgentModel).where(AgentModel.id == agent.id).values(
            name=agent.name,
            description=agent.description,
            system_prompt=agent.system_prompt,
            tool_ids=agent.tool_ids,
            is_active=agent.is_active,
            updated_at=agent.updated_at
        )
        await self.session.execute(stmt)
        await self.session.commit()
        return agent
    
    async def delete(self, agent_id: uuid.UUID) -> bool:
        """Delete agent"""
        stmt = delete(AgentModel).where(AgentModel.id == agent_id)
        result = await self.session.execute(stmt)
        await self.session.commit()
        return result.rowcount > 0
    
    def _to_entity(self, db_agent: AgentModel) -> Agent:
        """Convert database model to entity"""
        return Agent(
            id=db_agent.id,
            user_id=db_agent.user_id,
            name=db_agent.name,
            description=db_agent.description,
            system_prompt=db_agent.system_prompt,
            tool_ids=db_agent.tool_ids or [],
            is_active=db_agent.is_active,
            created_at=db_agent.created_at,
            updated_at=db_agent.updated_at
        )


class UserAgentChatRepository(IUserAgentChatRepository):
    """User-Agent chat repository implementation"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, chat: UserAgentChat) -> UserAgentChat:
        """Create a new chat session"""
        db_chat = UserAgentChatModel(
            id=chat.id,
            user_id=chat.user_id,
            agent_id=chat.agent_id,
            chat_id=chat.chat_id,
            title=chat.title,
            created_at=chat.created_at,
            updated_at=chat.updated_at
        )
        self.session.add(db_chat)
        await self.session.commit()
        await self.session.refresh(db_chat)
        return self._to_entity(db_chat)
    
    async def get_by_id(self, chat_id: uuid.UUID) -> Optional[UserAgentChat]:
        """Get chat session by ID"""
        stmt = select(UserAgentChatModel).where(UserAgentChatModel.id == chat_id)
        result = await self.session.execute(stmt)
        db_chat = result.scalar_one_or_none()
        return self._to_entity(db_chat) if db_chat else None
    
    async def get_by_chat_id(self, chat_id: uuid.UUID) -> Optional[UserAgentChat]:
        """Get chat session by chat_id"""
        stmt = select(UserAgentChatModel).where(UserAgentChatModel.chat_id == chat_id)
        result = await self.session.execute(stmt)
        db_chat = result.scalar_one_or_none()
        return self._to_entity(db_chat) if db_chat else None
    
    async def get_by_user_and_agent(self, user_id: uuid.UUID, agent_id: uuid.UUID) -> List[UserAgentChat]:
        """Get all chat sessions for a user and agent"""
        stmt = select(UserAgentChatModel).where(
            UserAgentChatModel.user_id == user_id,
            UserAgentChatModel.agent_id == agent_id
        ).order_by(UserAgentChatModel.updated_at.desc())
        result = await self.session.execute(stmt)
        db_chats = result.scalars().all()
        return [self._to_entity(db_chat) for db_chat in db_chats]
    
    async def update(self, chat: UserAgentChat) -> UserAgentChat:
        """Update a chat session"""
        stmt = update(UserAgentChatModel).where(
            UserAgentChatModel.id == chat.id
        ).values(
            title=chat.title,
            updated_at=chat.updated_at
        ).returning(UserAgentChatModel)
        
        result = await self.session.execute(stmt)
        await self.session.commit()
        db_chat = result.scalar_one()
        return self._to_entity(db_chat)
    
    async def delete(self, session_id: uuid.UUID) -> bool:
        """Delete a chat session by session ID"""
        stmt = delete(UserAgentChatModel).where(UserAgentChatModel.id == session_id)
        result = await self.session.execute(stmt)
        await self.session.commit()
        return result.rowcount > 0
    
    def _to_entity(self, db_chat: UserAgentChatModel) -> UserAgentChat:
        """Convert database model to entity"""
        return UserAgentChat(
            id=db_chat.id,
            user_id=db_chat.user_id,
            agent_id=db_chat.agent_id,
            chat_id=db_chat.chat_id,
            title=db_chat.title,
            created_at=db_chat.created_at,
            updated_at=db_chat.updated_at
        ) 