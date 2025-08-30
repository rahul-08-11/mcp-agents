from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
import uuid

from ...schemas.tool_schemas import (
    CreateToolRequest,
    UpdateToolRequest,
    ToolResponse,
    ToolsListResponse,
    AvailableToolResponse,
)
from ....application.use_cases.tool_use_cases import ToolUseCase
from ....core.entities.tool import AuthType
from ....core.exceptions.exceptions import (
    ToolNotFoundError,
    ToolAlreadyConnectedError,
    UserNotFoundError
)
from ....presentation.middleware.auth import get_current_user_id
from ....infrastructure.database.repositories import ToolRepository, UserRepository
from ....infrastructure.database.database import get_async_session
from sqlalchemy.ext.asyncio import AsyncSession


router = APIRouter(tags=["tools"])


async def get_tool_use_case(session: AsyncSession = Depends(get_async_session)) -> ToolUseCase:
    """Dependency to get tool use case with repositories"""
    tool_repository = ToolRepository(session)
    user_repository = UserRepository(session)
    return ToolUseCase(tool_repository, user_repository)


@router.post("/", response_model=ToolResponse, status_code=status.HTTP_201_CREATED)
async def create_tool(
    request: CreateToolRequest,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    tool_use_case: ToolUseCase = Depends(get_tool_use_case)
):
    """Create a new MCP tool connection"""
    try:
        tool = await tool_use_case.create_tool(
            user_id=current_user_id,
            tool_name=request.tool_name,
            connection_name=request.connection_name,
            auth_type=AuthType(request.auth_type),
            credentials=request.credentials,
            metadata=request.metadata
        )
        
        return ToolResponse(
            id=str(tool.id),
            tool_name=tool.tool_name,
            connection_name=tool.connection_name,
            auth_type=tool.auth_type.value,
            is_active=tool.is_active,
            expires_at=tool.expires_at,
            created_at=tool.created_at,
            updated_at=tool.updated_at
        )
    except UserNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    except ToolAlreadyConnectedError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=ToolsListResponse)
async def get_user_tools(
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    tool_use_case: ToolUseCase = Depends(get_tool_use_case)
):
    """Get all MCP tools for the current user"""
    try:
        tools = await tool_use_case.get_user_tools(current_user_id)
        
        tool_responses = [
            ToolResponse(
                id=str(tool.id),
                tool_name=tool.tool_name,
                connection_name=tool.connection_name,
                auth_type=tool.auth_type.value,
                is_active=tool.is_active,
                expires_at=tool.expires_at,
                created_at=tool.created_at,
                updated_at=tool.updated_at
            )
            for tool in tools
        ]
        
        return ToolsListResponse(tools=tool_responses, total=len(tool_responses))
    except UserNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")


@router.get("/available", response_model=List[AvailableToolResponse])
async def get_available_tools(
    tool_use_case: ToolUseCase = Depends(get_tool_use_case)
):
    """Get list of available MCP tools that can be connected"""
    available_tools = await tool_use_case.get_available_tools()
    
    return [
        AvailableToolResponse(
            tool_name=tool.tool_name,
            display_name=tool.display_name,
            description=tool.description,
            auth_type=tool.auth_type.value,
            required_fields=tool.required_fields,
            optional_fields=tool.optional_fields,
            setup_instructions=tool.setup_instructions
        )
        for tool in available_tools
    ]


@router.get("/{tool_id}", response_model=ToolResponse)
async def get_tool(
    tool_id: str,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    tool_use_case: ToolUseCase = Depends(get_tool_use_case)
):
    """Get a specific MCP tool by ID"""
    try:
        tool_uuid = uuid.UUID(tool_id)
        tool = await tool_use_case.get_tool(current_user_id, tool_uuid)
        
        return ToolResponse(
            id=str(tool.id),
            tool_name=tool.tool_name,
            connection_name=tool.connection_name,
            auth_type=tool.auth_type.value,
            is_active=tool.is_active,
            expires_at=tool.expires_at,
            created_at=tool.created_at,
            updated_at=tool.updated_at
        )
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tool ID format")
    except ToolNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tool not found")


@router.put("/{tool_id}", response_model=ToolResponse)
async def update_tool(
    tool_id: str,
    request: UpdateToolRequest,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    tool_use_case: ToolUseCase = Depends(get_tool_use_case)
):
    """Update an existing MCP tool connection"""
    try:
        tool_uuid = uuid.UUID(tool_id)
        tool = await tool_use_case.update_tool(
            user_id=current_user_id,
            tool_id=tool_uuid,
            connection_name=request.connection_name,
            credentials=request.credentials,
            metadata=request.metadata
        )
        
        return ToolResponse(
            id=str(tool.id),
            tool_name=tool.tool_name,
            connection_name=tool.connection_name,
            auth_type=tool.auth_type.value,
            is_active=tool.is_active,
            expires_at=tool.expires_at,
            created_at=tool.created_at,
            updated_at=tool.updated_at
        )
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tool ID format")
    except ToolNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tool not found")


@router.delete("/{tool_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tool(
    tool_id: str,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    tool_use_case: ToolUseCase = Depends(get_tool_use_case)
):
    """Delete an MCP tool connection"""
    try:
        tool_uuid = uuid.UUID(tool_id)
        await tool_use_case.delete_tool(current_user_id, tool_uuid)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tool ID format")
    except ToolNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tool not found")


@router.post("/{tool_id}/activate", response_model=ToolResponse)
async def activate_tool(
    tool_id: str,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    tool_use_case: ToolUseCase = Depends(get_tool_use_case)
):
    """Activate an MCP tool connection"""
    try:
        tool_uuid = uuid.UUID(tool_id)
        tool = await tool_use_case.activate_tool(current_user_id, tool_uuid)
        
        return ToolResponse(
            id=str(tool.id),
            tool_name=tool.tool_name,
            connection_name=tool.connection_name,
            auth_type=tool.auth_type.value,
            is_active=tool.is_active,
            expires_at=tool.expires_at,
            created_at=tool.created_at,
            updated_at=tool.updated_at
        )
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tool ID format")
    except ToolNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tool not found")


@router.post("/{tool_id}/deactivate", response_model=ToolResponse)
async def deactivate_tool(
    tool_id: str,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    tool_use_case: ToolUseCase = Depends(get_tool_use_case)
):
    """Deactivate an MCP tool connection"""
    try:
        tool_uuid = uuid.UUID(tool_id)
        tool = await tool_use_case.deactivate_tool(current_user_id, tool_uuid)
        
        return ToolResponse(
            id=str(tool.id),
            tool_name=tool.tool_name,
            connection_name=tool.connection_name,
            auth_type=tool.auth_type.value,
            is_active=tool.is_active,
            expires_at=tool.expires_at,
            created_at=tool.created_at,
            updated_at=tool.updated_at
        )
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tool ID format")
    except ToolNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tool not found") 