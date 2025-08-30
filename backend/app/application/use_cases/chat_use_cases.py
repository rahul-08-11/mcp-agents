from typing import List, Optional
import uuid
from datetime import datetime

from ...core.entities.chat import UserAgentChat
from ...core.interfaces.repositories import IUserAgentChatRepository, IAgentRepository, IUserRepository, IToolRepository
from ...core.exceptions.exceptions import AgentNotFoundError, AgentAccessError, UserNotFoundError
from ...infrastructure.ai.agent_service import IAgentService


class ChatUseCase:
    """Use case for chat session management"""
    
    def __init__(
        self, 
        chat_repository: IUserAgentChatRepository,
        agent_repository: IAgentRepository,
        user_repository: IUserRepository,
        tool_repository: IToolRepository,
        agent_service: IAgentService
    ):
        self.chat_repository = chat_repository
        self.agent_repository = agent_repository
        self.user_repository = user_repository
        self.tool_repository = tool_repository
        self.agent_service = agent_service
    
    async def create_chat_session(
        self, 
        user_id: uuid.UUID, 
        agent_id: uuid.UUID, 
        title: Optional[str] = None
    ) -> UserAgentChat:
        """Create a new chat session"""
        # Verify user exists
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise UserNotFoundError("User not found")
        
        # Verify agent exists and user has access
        agent = await self.agent_repository.get_by_id(agent_id)
        if not agent:
            raise AgentNotFoundError("Agent not found")
        
        if agent.user_id != user_id:
            raise AgentAccessError("Access denied to this agent")
        
        # Create new chat session
        chat = UserAgentChat(
            id=uuid.uuid4(),
            user_id=user_id,
            agent_id=agent_id,
            chat_id=uuid.uuid4(),  # Unique chat session identifier
            title=title or "New Chat",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        return await self.chat_repository.create(chat)
    
    async def get_chat_session(self, chat_session_id: uuid.UUID, user_id: uuid.UUID) -> UserAgentChat:
        """Get a specific chat session"""
        chat = await self.chat_repository.get_by_id(chat_session_id)
        if not chat:
            raise AgentNotFoundError("Chat session not found")
        
        if chat.user_id != user_id:
            raise AgentAccessError("Access denied to this chat session")
        
        return chat
    
    async def get_chat_sessions_by_agent(self, user_id: uuid.UUID, agent_id: uuid.UUID) -> List[UserAgentChat]:
        """Get all chat sessions for a user and agent"""
        # Verify agent exists and user has access
        agent = await self.agent_repository.get_by_id(agent_id)
        if not agent:
            raise AgentNotFoundError("Agent not found")
        
        if agent.user_id != user_id:
            raise AgentAccessError("Access denied to this agent")
        
        return await self.chat_repository.get_by_user_and_agent(user_id, agent_id)
    
    async def update_chat_session(
        self, 
        chat_session_id: uuid.UUID, 
        user_id: uuid.UUID, 
        title: Optional[str] = None
    ) -> UserAgentChat:
        """Update a chat session"""
        chat = await self.get_chat_session(chat_session_id, user_id)
        
        if title is not None:
            chat.title = title
        
        chat.updated_at = datetime.utcnow()
        
        return await self.chat_repository.update(chat)
    
    async def delete_chat_session(self, chat_session_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        """Delete a chat session"""
        # Verify the chat session exists and user has access
        chat = await self.get_chat_session(chat_session_id, user_id)
        
        # Delete the chat session
        result = await self.chat_repository.delete(chat_session_id)
        
        return result
    
    async def send_message(
        self, 
        chat_session_id: uuid.UUID, 
        user_id: uuid.UUID, 
        message: str, 
        image_urls: Optional[List[str]] = None
    ) -> str:
        """Send a message in a chat session"""
        # Get and verify chat session
        chat = await self.get_chat_session(chat_session_id, user_id)
        
        # Get agent and verify it's active
        agent = await self.agent_repository.get_by_id(chat.agent_id)
        if not agent or not agent.is_active:
            raise AgentAccessError("Agent is not active")
        
        # Get tools for the agent
        tools = []
        if agent.tool_ids:
            for tool_id_str in agent.tool_ids:
                try:
                    tool_id = uuid.UUID(tool_id_str)
                    tool = await self.tool_repository.get_by_id(tool_id)
                    if tool and tool.is_active:
                        tools.append(tool)
                except ValueError:
                    # Skip invalid tool IDs
                    continue
        
        # Use agent service to generate response with chat_id
        response = await self.agent_service.chat(
            agent=agent,
            user_id=user_id,
            chat_id=chat.chat_id,  # Pass chat_id for thread identification
            message=message,
            tools=tools,
            image_urls=image_urls or []
        )
        
        # Update chat session timestamp
        chat.updated_at = datetime.utcnow()
        await self.chat_repository.update(chat)
        
        return response
    
    async def get_chat_history(
        self, 
        chat_session_id: uuid.UUID, 
        user_id: uuid.UUID, 
        limit: int = 50, 
        offset: int = 0
    ) -> List[dict]:
        """Get conversation history for a chat session"""
        # Get and verify chat session
        chat = await self.get_chat_session(chat_session_id, user_id)
        
        # Get agent
        agent = await self.agent_repository.get_by_id(chat.agent_id)
        if not agent:
            raise AgentNotFoundError("Agent not found")
        
        return await self.agent_service.get_conversation_history(
            agent=agent,
            user_id=user_id,
            chat_id=chat.chat_id,  # Pass chat_id for thread identification
            limit=limit,
            offset=offset
        ) 