from typing import List, Optional
import uuid

from ...core.entities.user import User
from ...core.entities.agent import Agent
from ...core.entities.tool import Tool
from ...core.interfaces.repositories import IAgentRepository, IUserRepository, IToolRepository
from ...core.exceptions.exceptions import (
    AgentNotFoundError, 
    AgentAccessError, 
    UserNotFoundError,
    ToolNotFoundError
)
from ...infrastructure.ai.agent_service import IAgentService


class AgentUseCase:
    """Agent-related business use cases"""
    
    def __init__(self, agent_repository: IAgentRepository, 
                 user_repository: IUserRepository,
                 tool_repository: IToolRepository,
                 agent_service: IAgentService):
        self.agent_repository = agent_repository
        self.user_repository = user_repository
        self.tool_repository = tool_repository
        self.agent_service = agent_service
    
    async def create_agent(self, user_id: uuid.UUID, name: str, 
                          description: Optional[str], system_prompt: str,
                          tool_ids: List[str]) -> Agent:
        """Create a new AI agent"""
        # Verify user exists
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User {user_id} not found")
        
        # Verify all tools exist and belong to the user
        for tool_id_str in tool_ids:
            try:
                tool_id = uuid.UUID(tool_id_str)
                tool = await self.tool_repository.get_by_id(tool_id)
                if not tool:
                    raise ToolNotFoundError(f"Tool {tool_id} not found")
                if tool.user_id != user_id:
                    raise ToolNotFoundError(f"Tool {tool_id} not found")  # Don't reveal it exists
            except ValueError:
                raise ToolNotFoundError(f"Invalid tool ID format: {tool_id_str}")
        
        # Create agent entity
        agent = Agent(
            id=uuid.uuid4(),
            user_id=user_id,
            name=name,
            description=description,
            system_prompt=system_prompt,
            tool_ids=tool_ids,
            is_active=True
        )
        
        return await self.agent_repository.create(agent)
    
    async def get_user_agents(self, user_id: uuid.UUID) -> List[Agent]:
        """Get all agents for a user"""
        # Verify user exists
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User {user_id} not found")
        
        return await self.agent_repository.get_by_user_id(user_id)
    
    async def get_agent_by_id(self, agent_id: uuid.UUID, user_id: uuid.UUID) -> Agent:
        """Get a specific agent by ID (with user ownership check)"""
        agent = await self.agent_repository.get_by_id(agent_id)
        if not agent:
            raise AgentNotFoundError(f"Agent {agent_id} not found")
        
        # Verify ownership
        if agent.user_id != user_id:
            raise AgentAccessError(f"You don't have access to agent {agent_id}")
        
        return agent
    
    async def update_agent(self, agent_id: uuid.UUID, user_id: uuid.UUID,
                          name: Optional[str] = None,
                          description: Optional[str] = None,
                          system_prompt: Optional[str] = None,
                          tool_ids: Optional[List[str]] = None) -> Agent:
        """Update an existing agent"""
        agent = await self.get_agent_by_id(agent_id, user_id)
        
        # If updating tools, verify they all exist and belong to the user
        if tool_ids is not None:
            for tool_id_str in tool_ids:
                try:
                    tool_id = uuid.UUID(tool_id_str)
                    tool = await self.tool_repository.get_by_id(tool_id)
                    if not tool:
                        raise ToolNotFoundError(f"Tool {tool_id} not found")
                    if tool.user_id != user_id:
                        raise ToolNotFoundError(f"Tool {tool_id} not found")
                except ValueError:
                    raise ToolNotFoundError(f"Invalid tool ID format: {tool_id_str}")
            
            agent.tool_ids = tool_ids
        
        # Update other fields
        if name is not None:
            agent.name = name
        if description is not None:
            agent.description = description
        if system_prompt is not None:
            agent.system_prompt = system_prompt
        
        return await self.agent_repository.update(agent)
    
    async def delete_agent(self, agent_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        """Delete an agent"""
        agent = await self.get_agent_by_id(agent_id, user_id)
        return await self.agent_repository.delete(agent_id)
    
    async def activate_agent(self, agent_id: uuid.UUID, user_id: uuid.UUID) -> Agent:
        """Activate an agent"""
        agent = await self.get_agent_by_id(agent_id, user_id)
        agent.is_active = True
        return await self.agent_repository.update(agent)
    
    async def deactivate_agent(self, agent_id: uuid.UUID, user_id: uuid.UUID) -> Agent:
        """Deactivate an agent"""
        agent = await self.get_agent_by_id(agent_id, user_id)
        agent.is_active = False
        return await self.agent_repository.update(agent)
    
    async def chat_with_agent(self, agent_id: uuid.UUID, user_id: uuid.UUID,
                             message: str, image_urls: Optional[List[str]] = None) -> str:
        """Chat with an AI agent"""
        agent = await self.get_agent_by_id(agent_id, user_id)
        
        if not agent.is_active:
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
        
        # Use agent service to generate response with temporary chat_id for backward compatibility
        temp_chat_id = uuid.uuid4()  # For legacy endpoints, use a temporary chat_id
        response = await self.agent_service.chat(
            agent=agent,
            user_id=user_id,
            chat_id=temp_chat_id,
            message=message,
            tools=tools,
            image_urls=image_urls or []
        )
        
        return response
    
    async def get_chat_history(self, agent_id: uuid.UUID, user_id: uuid.UUID,
                              limit: int = 50, offset: int = 0) -> List[dict]:
        """Get conversation history for an agent and user"""
        agent = await self.get_agent_by_id(agent_id, user_id)
        
        # Use temporary chat_id for backward compatibility with legacy endpoints
        temp_chat_id = uuid.uuid4()
        return await self.agent_service.get_conversation_history(
            agent=agent,
            user_id=user_id,
            chat_id=temp_chat_id,
            limit=limit,
            offset=offset
        ) 