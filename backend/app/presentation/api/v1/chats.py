from typing import List
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...schemas.chat_schemas import (
    CreateChatSessionRequest,
    UpdateChatSessionRequest,
    ChatMessageRequest,
    ChatSessionResponse,
    ChatSessionListResponse,
    ChatMessageResponse,
    ChatHistoryResponse
)
from ....application.use_cases.chat_use_cases import ChatUseCase
from ....infrastructure.database.repositories import UserRepository, ToolRepository, AgentRepository, UserAgentChatRepository
from ....infrastructure.ai.agent_service import LangChainAgentService
from ....infrastructure.database.database import get_async_session
from ....core.exceptions.exceptions import (
    AgentNotFoundError, 
    AgentAccessError, 
    UserNotFoundError
)
from ....presentation.middleware.auth import get_current_user_id


router = APIRouter()


async def get_chat_use_case(session: AsyncSession = Depends(get_async_session)) -> ChatUseCase:
    """Dependency to get chat use case"""
    chat_repository = UserAgentChatRepository(session)
    agent_repository = AgentRepository(session)
    user_repository = UserRepository(session)
    tool_repository = ToolRepository(session)
    agent_service = LangChainAgentService()
    
    return ChatUseCase(
        chat_repository=chat_repository,
        agent_repository=agent_repository,
        user_repository=user_repository,
        tool_repository=tool_repository,
        agent_service=agent_service
    )


@router.post("/{agent_id}/chats", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_chat_session(
    agent_id: uuid.UUID,
    request: CreateChatSessionRequest,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    chat_use_case: ChatUseCase = Depends(get_chat_use_case)
):
    """Create a new chat session with an agent"""
    try:
        chat_session = await chat_use_case.create_chat_session(
            user_id=current_user_id,
            agent_id=agent_id,
            title=request.title
        )
        return ChatSessionResponse.model_validate(chat_session)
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
    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    except Exception as e:
        print(f"Failed to create chat session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create chat session"
        )


@router.get("/{agent_id}/chats", response_model=ChatSessionListResponse)
async def get_chat_sessions(
    agent_id: uuid.UUID,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    chat_use_case: ChatUseCase = Depends(get_chat_use_case)
):
    """Get all chat sessions for an agent"""
    try:
        chat_sessions = await chat_use_case.get_chat_sessions_by_agent(
            user_id=current_user_id,
            agent_id=agent_id
        )
        return ChatSessionListResponse(
            sessions=[ChatSessionResponse.model_validate(session) for session in chat_sessions],
            total=len(chat_sessions)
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
        print(f"Failed to get chat sessions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve chat sessions"
        )


@router.get("/{agent_id}/chats/{chat_session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    agent_id: uuid.UUID,
    chat_session_id: uuid.UUID,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    chat_use_case: ChatUseCase = Depends(get_chat_use_case)
):
    """Get a specific chat session"""
    try:
        chat_session = await chat_use_case.get_chat_session(
            chat_session_id=chat_session_id,
            user_id=current_user_id
        )
        return ChatSessionResponse.model_validate(chat_session)
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    except AgentAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this chat session"
        )
    except Exception as e:
        print(f"Failed to get chat session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve chat session"
        )


@router.put("/{agent_id}/chats/{chat_session_id}", response_model=ChatSessionResponse)
async def update_chat_session(
    agent_id: uuid.UUID,
    chat_session_id: uuid.UUID,
    request: UpdateChatSessionRequest,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    chat_use_case: ChatUseCase = Depends(get_chat_use_case)
):
    """Update a chat session (e.g., change title)"""
    try:
        chat_session = await chat_use_case.update_chat_session(
            chat_session_id=chat_session_id,
            user_id=current_user_id,
            title=request.title
        )
        return ChatSessionResponse.model_validate(chat_session)
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    except AgentAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this chat session"
        )
    except Exception as e:
        print(f"Failed to update chat session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update chat session"
        )


@router.delete("/{agent_id}/chats/{chat_session_id}")
async def delete_chat_session(
    agent_id: uuid.UUID,
    chat_session_id: uuid.UUID,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    chat_use_case: ChatUseCase = Depends(get_chat_use_case)
):
    """Delete a chat session"""
    try:
        success = await chat_use_case.delete_chat_session(
            chat_session_id=chat_session_id,
            user_id=current_user_id
        )
        if success:
            return {"message": "Chat session deleted successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to delete chat session"
            )
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    except AgentAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this chat session"
        )
    except Exception as e:
        print(f"Failed to delete chat session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete chat session"
        )


@router.post("/{agent_id}/chats/{chat_session_id}/messages", response_model=ChatMessageResponse)
async def send_message(
    agent_id: uuid.UUID,
    chat_session_id: uuid.UUID,
    request: ChatMessageRequest,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    chat_use_case: ChatUseCase = Depends(get_chat_use_case)
):
    """Send a message in a chat session"""
    try:
        response = await chat_use_case.send_message(
            chat_session_id=chat_session_id,
            user_id=current_user_id,
            message=request.message,
            image_urls=request.image_urls
        )
        
        # Get the chat session to include chat_id in response
        chat_session = await chat_use_case.get_chat_session(
            chat_session_id=chat_session_id,
            user_id=current_user_id
        )
        
        return ChatMessageResponse(
            response=response,
            agent_id=agent_id,
            chat_id=chat_session.chat_id
        )
    except AgentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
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


@router.get("/{agent_id}/chats/{chat_session_id}/messages", response_model=ChatHistoryResponse)
async def get_chat_history(
    agent_id: uuid.UUID,
    chat_session_id: uuid.UUID,
    limit: int = 50,
    offset: int = 0,
    current_user_id: uuid.UUID = Depends(get_current_user_id),
    chat_use_case: ChatUseCase = Depends(get_chat_use_case)
):
    """Get chat history for a specific chat session"""
    try:
        messages = await chat_use_case.get_chat_history(
            chat_session_id=chat_session_id,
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
            detail="Chat session not found"
        )
    except AgentAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this chat session"
        )
    except Exception as e:
        print(f"Failed to get chat history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve chat history"
        ) 