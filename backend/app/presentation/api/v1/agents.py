from typing import List
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...schemas.agent_schemas import (
    CreateAgentRequest,
    UpdateAgentRequest,
    AgentResponse,
    AgentWithToolsResponse,
    AgentListResponse,
    ChatRequest,
    ChatResponse,
    ChatHistoryResponse
)
from ....application.use_cases.agent_use_cases import AgentUseCase
from ....infrastructure.database.repositories import UserRepository, ToolRepository, AgentRepository
from ....infrastructure.ai.agent_service import LangChainAgentService
from ....infrastructure.database.database import get_async_session
from ....core.exceptions.exceptions import (
    AgentNotFoundError, 
    AgentAccessError, 
    UserNotFoundError,
    ToolNotFoundError
)
from ....presentation.middleware.auth import get_current_user_id


router = APIRouter()


async def get_agent_use_case(session: AsyncSession = Depends(get_async_session)) -> AgentUseCase:
    """Dependency to get agent use case"""
    agent_repository = AgentRepository(session)
    user_repository = UserRepository(session)
    tool_repository = ToolRepository(session)
    agent_service = LangChainAgentService()
    return AgentUseCase(agent_repository, user_repository, tool_repository, agent_service)


@router.post("/", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    request: CreateAgentRequest,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    agent_use_case: AgentUseCase = Depends(get_agent_use_case)
):
    """Create a new AI agent"""
    try:
        agent = await agent_use_case.create_agent(
            user_id=current_user_id,
            name=request.name,
            description=request.description,
            system_prompt=request.system_prompt,
            tool_ids=request.tool_ids
        )
        return AgentResponse.model_validate(agent)
    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    except ToolNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or more selected tools not found or not accessible"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create agent"
        )


@router.get("/", response_model=AgentListResponse)
async def list_agents(
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    agent_use_case: AgentUseCase = Depends(get_agent_use_case)
):
    """Get all agents for the current user"""
    try:
        agents = await agent_use_case.get_user_agents(current_user_id)
        return AgentListResponse(
            agents=[AgentResponse.model_validate(agent) for agent in agents],
            total=len(agents)
        )
    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve agents"
        )


@router.get("/{agent_id}", response_model=AgentWithToolsResponse)
async def get_agent(
    agent_id: uuid.UUID,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    agent_use_case: AgentUseCase = Depends(get_agent_use_case),
    session: AsyncSession = Depends(get_async_session)
):
    """Get a specific agent with tool details"""
    try:
        agent = await agent_use_case.get_agent_by_id(agent_id, current_user_id)
        
        # Get tool details
        tool_repository = ToolRepository(session)
        tools_data = []
        
        if agent.tool_ids:  # Check if tool_ids is not None
            for tool_id_str in agent.tool_ids:
                try:
                    tool_id = uuid.UUID(tool_id_str)  # Convert string to UUID
                    tool = await tool_repository.get_by_id(tool_id)
                    if tool and tool.is_active:
                        tools_data.append({
                            "id": str(tool.id),
                            "tool_name": tool.tool_name,
                            "connection_name": tool.connection_name,
                            "auth_type": tool.auth_type.value
                        })
                except (ValueError, TypeError):
                    # Skip invalid UUIDs
                    continue
        
        # Convert agent to response with tools
        agent_dict = AgentResponse.model_validate(agent).model_dump()
        agent_dict["tools"] = tools_data
        
        return AgentWithToolsResponse(**agent_dict)
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    except AgentAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this agent"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve agent"
        )


@router.put("/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: uuid.UUID,
    request: UpdateAgentRequest,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    agent_use_case: AgentUseCase = Depends(get_agent_use_case)
):
    """Update an existing agent"""
    try:
        agent = await agent_use_case.update_agent(
            agent_id=agent_id,
            user_id=current_user_id,
            name=request.name,
            description=request.description,
            system_prompt=request.system_prompt,
            tool_ids=request.tool_ids
        )
        return AgentResponse.model_validate(agent)
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    except AgentAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this agent"
        )
    except ToolNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or more selected tools not found or not accessible"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update agent"
        )


@router.delete("/{agent_id}")
async def delete_agent(
    agent_id: uuid.UUID,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    agent_use_case: AgentUseCase = Depends(get_agent_use_case)
):
    """Delete an agent"""
    try:
        success = await agent_use_case.delete_agent(agent_id, current_user_id)
        if success:
            return {"message": "Agent deleted successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to delete agent"
            )
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    except AgentAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this agent"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete agent"
        )


@router.post("/{agent_id}/activate")
async def activate_agent(
    agent_id: uuid.UUID,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    agent_use_case: AgentUseCase = Depends(get_agent_use_case)
):
    """Activate an agent"""
    try:
        agent = await agent_use_case.activate_agent(agent_id, current_user_id)
        return {"message": "Agent activated successfully", "agent_id": str(agent.id)}
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    except AgentAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this agent"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to activate agent"
        )


@router.post("/{agent_id}/deactivate")
async def deactivate_agent(
    agent_id: uuid.UUID,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    agent_use_case: AgentUseCase = Depends(get_agent_use_case)
):
    """Deactivate an agent"""
    try:
        agent = await agent_use_case.deactivate_agent(agent_id, current_user_id)
        return {"message": "Agent deactivated successfully", "agent_id": str(agent.id)}
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    except AgentAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this agent"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to deactivate agent"
        )


@router.get("/{agent_id}/chat/history", response_model=ChatHistoryResponse)
async def get_chat_history(
    agent_id: uuid.UUID,
    limit: int = 50,
    offset: int = 0,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    agent_use_case: AgentUseCase = Depends(get_agent_use_case)
):
    """Get chat history for an agent"""
    try:
        messages = await agent_use_case.get_chat_history(
            agent_id=agent_id,
            user_id=current_user_id,
            limit=limit + 1,  # Get one extra to check if there are more
            offset=offset
        )
        
        # Check if there are more messages
        has_more = len(messages) > limit
        if has_more:
            messages = messages[:limit]  # Remove the extra message
        
        # Convert to ChatMessage objects
        formatted_messages = []
        for msg in messages:
            formatted_messages.append({
                "content": msg["content"],
                "sender": msg["sender"],
                "timestamp": msg.get("timestamp"),
                "images": msg.get("images")
            })
        
        return ChatHistoryResponse(
            messages=formatted_messages,
            total_count=len(formatted_messages),
            has_more=has_more
        )
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    except AgentAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this agent"
        )
    except Exception as e:
        print(f"Failed to get chat history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve chat history"
        )


@router.post("/{agent_id}/chat", response_model=ChatResponse)
async def chat_with_agent(
    agent_id: uuid.UUID,
    request: ChatRequest,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    agent_use_case: AgentUseCase = Depends(get_agent_use_case)
):
    """Chat with an AI agent"""
    try:
        response = await agent_use_case.chat_with_agent(
            agent_id=agent_id,
            user_id=current_user_id,
            message=request.message,
            image_urls=request.image_urls
        )
        
        return ChatResponse(
            response=response,
            agent_id=agent_id
        )
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    except AgentAccessError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        print(f"Chat error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process chat message"
        ) 