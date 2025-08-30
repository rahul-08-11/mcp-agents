from typing import List, Optional, Dict, Any
import uuid

from ...core.entities.user import User
from ...core.entities.tool import Tool, AuthType, AvailableTool
from ...core.interfaces.repositories import IToolRepository, IUserRepository
from ...core.exceptions.exceptions import (
    ToolNotFoundError, 
    ToolAlreadyConnectedError, 
    UserNotFoundError
)


class ToolUseCase:
    """Tool-related business use cases"""
    
    def __init__(self, tool_repository: IToolRepository, user_repository: IUserRepository):
        self.tool_repository = tool_repository
        self.user_repository = user_repository
    
    async def create_tool(self, user_id: uuid.UUID, tool_name: str, connection_name: str, 
                         auth_type: AuthType, credentials: Dict[str, Any], 
                         metadata: Optional[Dict[str, Any]] = None) -> Tool:
        """Create a new MCP tool connection"""
        # Verify user exists
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User {user_id} not found")
        
        # Create tool entity
        tool = Tool(
            id=uuid.uuid4(),
            user_id=user_id,
            tool_name=tool_name,
            connection_name=connection_name,
            auth_type=auth_type,
            credentials=credentials,
            tool_metadata=metadata or {},
            is_active=True
        )
        
        return await self.tool_repository.create(tool)
    
    async def get_user_tools(self, user_id: uuid.UUID) -> List[Tool]:
        """Get all MCP tools for a user"""
        # Verify user exists
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User {user_id} not found")
        
        return await self.tool_repository.get_by_user_id(user_id)
    
    async def get_tool(self, user_id: uuid.UUID, tool_id: uuid.UUID) -> Tool:
        """Get a specific tool by ID"""
        tool = await self.tool_repository.get_by_id(tool_id)
        if not tool:
            raise ToolNotFoundError(f"Tool {tool_id} not found")
        
        # Verify ownership
        if tool.user_id != user_id:
            raise ToolNotFoundError(f"Tool {tool_id} not found")
        
        return tool
    
    async def update_tool(self, user_id: uuid.UUID, tool_id: uuid.UUID, 
                         connection_name: Optional[str] = None,
                         credentials: Optional[Dict[str, Any]] = None,
                         metadata: Optional[Dict[str, Any]] = None) -> Tool:
        """Update an existing MCP tool connection"""
        tool = await self.get_tool(user_id, tool_id)
        
        # Update fields
        if connection_name is not None:
            tool.connection_name = connection_name
        if credentials is not None:
            tool.credentials = credentials
        if metadata is not None:
            tool.tool_metadata = metadata
        
        return await self.tool_repository.update(tool)
    
    async def delete_tool(self, user_id: uuid.UUID, tool_id: uuid.UUID) -> bool:
        """Delete a tool connection"""
        tool = await self.get_tool(user_id, tool_id)
        return await self.tool_repository.delete(tool_id)
    
    async def activate_tool(self, user_id: uuid.UUID, tool_id: uuid.UUID) -> Tool:
        """Activate a tool"""
        tool = await self.get_tool(user_id, tool_id)
        tool.is_active = True
        return await self.tool_repository.update(tool)
    
    async def deactivate_tool(self, user_id: uuid.UUID, tool_id: uuid.UUID) -> Tool:
        """Deactivate a tool"""
        tool = await self.get_tool(user_id, tool_id)
        tool.is_active = False
        return await self.tool_repository.update(tool)
    
    async def get_available_tools(self) -> List[AvailableTool]:
        """Get list of available MCP tools that can be connected"""
        return [
            AvailableTool(
                tool_name="woocommerce",
                display_name="WooCommerce",
                description="Connect to your WooCommerce store for product and order management",
                auth_type=AuthType.API_KEY,
                required_fields=["consumer_key", "consumer_secret", "store_url"],
                optional_fields=["webhook_secret"],
                setup_instructions="Go to WooCommerce > Settings > Advanced > REST API to create API keys"
            ),
            AvailableTool(
                tool_name="instagram",
                display_name="Instagram Business",
                description="Connect to Instagram Business API for content management and insights",
                auth_type=AuthType.OAUTH,
                required_fields=["access_token"],
                optional_fields=["business_account_id"],
                setup_instructions="Set up Instagram Business API access through Facebook Developer Console"
            ),
            AvailableTool(
                tool_name="twitter",
                display_name="X (Twitter)",
                description="Connect to X/Twitter API for social media management and posting",
                auth_type=AuthType.OAUTH,
                required_fields=["api_key", "api_secret", "access_token", "access_token_secret"],
                optional_fields=["bearer_token"],
                setup_instructions="Create a Twitter Developer account and generate API keys at developer.twitter.com"
            ),
            AvailableTool(
                tool_name="facebook",
                display_name="Facebook Pages",
                description="Connect to Facebook Pages API for social media management",
                auth_type=AuthType.OAUTH,
                required_fields=["access_token"],
                optional_fields=["page_id"],
                setup_instructions="Generate a Facebook Page Access Token through Facebook Developer Console"
            ),
            AvailableTool(
                tool_name="postgresql",
                display_name="PostgreSQL Database",
                description="Connect to PostgreSQL database for data operations and analytics",
                auth_type=AuthType.BASIC_AUTH,
                required_fields=["host", "port", "database", "username", "password"],
                optional_fields=["ssl_mode"],
                setup_instructions="Ensure your PostgreSQL server allows remote connections and create a database user"
            )
        ] 