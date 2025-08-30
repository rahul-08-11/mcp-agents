import os
import json
from abc import ABC, abstractmethod
from typing import List, Dict, Any
import uuid
from datetime import datetime

from langchain_openai import AzureChatOpenAI
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langchain_core.messages.utils import trim_messages, count_tokens_approximately
from langchain_core.tools import Tool as LangChainTool
from langchain_community.utilities import SearxSearchWrapper, OpenWeatherMapAPIWrapper

from ...core.entities.agent import Agent
from ...core.entities.tool import Tool
from ...infrastructure.external.mcp_client_builder import MCPClientBuilder
from ...infrastructure.external.crypto_service import CryptoService
from dotenv import load_dotenv

load_dotenv()


class IAgentService(ABC):
    """Abstract agent service interface"""
    
    @abstractmethod
    async def chat(self, agent: Agent, user_id: uuid.UUID, chat_id: uuid.UUID, message: str, 
                  tools: List[Tool], image_urls: List[str]) -> str:
        """Chat with an AI agent"""
        pass
    
    @abstractmethod
    async def get_conversation_history(self, agent: Agent, user_id: uuid.UUID, chat_id: uuid.UUID,
                                     limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Get conversation history for an agent and user"""
        pass


class LangChainAgentService(IAgentService):
    """LangChain-based AI agent service implementation"""
    
    def __init__(self):
        self.db_uri = os.getenv("AGENT_MEMORY_DATABASE_URI")
        self.crypto_service = CryptoService()
        
        # Initialize default tools
        search = SearxSearchWrapper(searx_host=os.getenv("SEARX_HOST"))
        weather = OpenWeatherMapAPIWrapper(openweathermap_api_key=os.getenv("OPENWEATHERMAP_API_KEY"))
        
        self.default_tools = [
            LangChainTool(
                name="weather",
                description="Get current weather by city, e.g. 'Delhi, IN'",
                func=weather.run,
                # return_direct=True
            ),
            LangChainTool(
                name="web_search",
                description="Search the web using Searx",
                func=lambda query: json.dumps(search.results(query, num_results=5)),
                # return_direct=True
            )
        ]
    
    def _decrypt_tool_credentials(self, tool: Tool) -> Dict[str, Any]:
        """Decrypt tool credentials from storage"""
        try:
            if isinstance(tool.credentials, dict):
                # Already decrypted (for development)
                return tool.credentials
            elif isinstance(tool.credentials, str):
                # Decrypt JSON string
                decrypted_json = self.crypto_service.decrypt(tool.credentials)
                return json.loads(decrypted_json) if decrypted_json else {}
            else:
                return {}
        except Exception as e:
            print(f"Failed to decrypt credentials for tool {tool.tool_name}: {e}")
            return {}
    
    async def chat(self, agent: Agent, user_id: uuid.UUID, chat_id: uuid.UUID, message: str, 
                  tools: List[Tool], image_urls: List[str]) -> str:
        """Chat with an AI agent using LangChain/LangGraph"""
        
        # Initialize LLM
        llm = AzureChatOpenAI(
            deployment_name=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
            model_name=os.getenv("AZURE_OPENAI_MODEL", "gpt-4"),
            openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            openai_api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            streaming=True
        )
        
        # Build tool list
        agent_tools = self.default_tools.copy()
        
        # Add MCP tools for connected services
        if tools:
            # Prepare tools with decrypted credentials
            tools_with_credentials = []
            for tool in tools:
                if tool.is_active:
                    decrypted_credentials = self._decrypt_tool_credentials(tool)
                    tools_with_credentials.append({
                        "name": tool.tool_name,
                        "credentials": decrypted_credentials
                    })
            
            if tools_with_credentials:
                try:
                    # Default plugins that don't need user credentials
                    default_plugins = ["trend", "mediaengine"]
                    
                    mcp_builder = MCPClientBuilder(tools_with_credentials, default_plugins)
                    mcp_client = await mcp_builder.create_mcp_client()
                    mcp_tools = await mcp_client.get_tools()
                    agent_tools.extend(mcp_tools)
                    
                    print(f"Successfully loaded {len(mcp_tools)} MCP tools for user {user_id}")
                except Exception as e:
                    print(f"Failed to initialize MCP tools: {e}")
        
        thread_id = f"{user_id}_{agent.id}_{chat_id}"
        print("thread_id", thread_id)
        config = {"configurable": {"thread_id": thread_id}}
        

        async with AsyncPostgresSaver.from_conn_string(self.db_uri) as postgres_checkpointer:
            await postgres_checkpointer.setup()
            agent_executor = create_react_agent(
                llm,
                agent_tools,
                prompt=agent.system_prompt or "You are a helpful AI assistant.",
                pre_model_hook=self._pre_model_hook,
                checkpointer=postgres_checkpointer
            )
            
            # Prepare message with optional images
            if image_urls:
                image_content = [{"type": "image_url", "image_url": {"url": url}} for url in image_urls]
                message = message + " Here are the image URLs:" + " ".join(image_urls)
            else:
                image_content = []
            
            message_content = [{"type": "text", "text": message}] + image_content
            human_message = HumanMessage(content=message_content)
            
            # Execute agent
            result = await agent_executor.ainvoke(
                {"messages": [human_message]}, 
                config=config
            )
            
            # Extract assistant response
            messages = result.get("messages", [])
            if not messages:
                return "No response generated."
           # Find the last meaningful AI message (not just tool calls)
            final_response = None
            for msg in reversed(messages):
                if isinstance(msg, AIMessage):
                    # Check if this AI message has actual content (not just tool calls)
                    content = getattr(msg, 'content', '')
                    tool_calls = getattr(msg, 'tool_calls', [])
                    
                    # If there's content and no pending tool calls, this is likely the final answer
                    if content and content.strip() and not tool_calls:
                        final_response = content
                        break
                    # If there's content and tool calls, check if it's a reasoning step
                    elif content and content.strip():
                        # This might be reasoning before tool call, keep looking but save as backup
                        if final_response is None:
                            final_response = content
            
            if final_response:
                return final_response
            else:
                # Fallback: get the very last message regardless of type
                last_msg = messages[-1]
                if hasattr(last_msg, 'content') and last_msg.content:
                    return str(last_msg.content)
                else:
                    return "Agent completed execution but provided no final response."
                    

    async def get_conversation_history(self, agent: Agent, user_id: uuid.UUID, chat_id: uuid.UUID,
                                     limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Get conversation history for an agent and user with pagination"""
        thread_id = f"{user_id}_{agent.id}_{chat_id}"
        
        try:
            async with AsyncPostgresSaver.from_conn_string(self.db_uri) as postgres_checkpointer:
                # Get conversation state using async method
                config = {"configurable": {"thread_id": thread_id}}
                conversation_tuple = await postgres_checkpointer.aget_tuple(config)
                
                if not conversation_tuple or not conversation_tuple.checkpoint:
                    return []
                
                # Access messages from the correct location in checkpoint data
                channel_values = conversation_tuple.checkpoint.get("channel_values", {})
                messages = channel_values.get("messages", [])
                
                if not messages:
                    return []
                
                # Convert LangChain messages to our format
                formatted_messages = []
                for msg in messages:  # Process in original order
                    if isinstance(msg, HumanMessage):
                        # Extract text content from message
                        content = msg.content
                        if isinstance(content, list):
                            text_content = ""
                            images = []
                            for item in content:
                                if isinstance(item, dict):
                                    if item.get("type") == "text":
                                        text_content = item.get("text", "")
                                    elif item.get("type") == "image_url":
                                        image_url = item.get("image_url", {})
                                        if isinstance(image_url, dict):
                                            images.append(image_url.get("url", ""))
                                        else:
                                            images.append(str(image_url))
                        else:
                            text_content = str(content)
                            images = []
                            
                        formatted_messages.append({
                            "content": text_content,
                            "sender": "user",
                            "timestamp": None,  # LangChain messages don't have timestamps by default
                            "images": images if images else None
                        })
                        
                    elif isinstance(msg, AIMessage):
                        formatted_messages.append({
                            "content": str(msg.content),
                            "sender": "agent",
                            "timestamp": None
                        })
                
                # Apply pagination (reverse for latest first, then paginate, then reverse back)
                reversed_messages = list(reversed(formatted_messages))
                start_idx = offset
                end_idx = offset + limit
                paginated_messages = reversed_messages[start_idx:end_idx]
                
                # Return in chronological order (oldest first)
                return list(reversed(paginated_messages))
                
        except Exception as e:
            print(f"Failed to get conversation history: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def _pre_model_hook(self, state):
        """Trim agent state to 30k tokens"""
        trimmed_messages = trim_messages(
            state["messages"],
            strategy="last",
            token_counter=count_tokens_approximately,
            max_tokens=10000,
            start_on="human",
            end_on=("human", "tool"),
        )
        return {"llm_input_messages": trimmed_messages} 