from typing import List, Dict, Any
from langchain_mcp_adapters.client import MultiServerMCPClient
import os
from dotenv import load_dotenv

load_dotenv()

class MCPClientBuilder:
    """Builder for MCP (Model Context Protocol) clients"""
    
    # Mapping from frontend tool names to MCP endpoint names
    TOOL_NAME_MAPPING = {
        "postgresql": "pg",
        "woocommerce": "woo",
        "instagram": "instagram",
        "twitter": "twitter", 
        "facebook": "facebook"
    }
    
    def __init__(self, tools_with_credentials: List[Dict[str, Any]], default_plugin_names: List[str] = None):
        """
        Initialize MCP client builder with user tools and their credentials
        
        Args:
            tools_with_credentials: List of dicts with 'name' and 'credentials' keys
            default_plugin_names: List of default plugin names (optional)
        """
        self.tools_with_credentials = tools_with_credentials
        self.default_plugin_names = default_plugin_names or []

    async def create_mcp_client(self) -> MultiServerMCPClient:
        """Create and configure MCP client with user tools and default plugins"""
        config = {}
        
        # Add user tools with their credentials
        for tool_info in self.tools_with_credentials:
            frontend_tool_name = tool_info["name"]
            credentials = tool_info["credentials"]
            print(credentials)
            # Map frontend name to MCP endpoint name
            mcp_tool_name = self.TOOL_NAME_MAPPING.get(frontend_tool_name, frontend_tool_name)
            
            config[mcp_tool_name] = {
                "transport": "streamable_http",
                "url": f"https://slsmanagement.com/{mcp_tool_name}/",
                "headers": self._create_tool_headers(frontend_tool_name, credentials),
            }
        
        # Add default plugins with hardcoded credentials (for system tools)
        for plugin in self.default_plugin_names:
            config[plugin] = {
                "transport": "streamable_http", 
                "url": f"https://slsmanagement.com/{plugin}/",
                "headers": self._create_default_headers(plugin),
            }
        print("config", config)
        return MultiServerMCPClient(config)

    def _create_tool_headers(self, tool_name: str, credentials: Dict[str, Any]) -> Dict[str, str]:
        """Create headers for user tools using their credentials"""
        headers = {}
        
        if tool_name == "woocommerce":
            headers.update({
                "x-consumer-key": credentials.get("consumer_key", ""),
                "x-consumer-secret": credentials.get("consumer_secret", ""),
                "x-store-url": credentials.get("store_url", "")
            })
        elif tool_name == "instagram":
            headers.update({
                "x-access-token": credentials.get("access_token", ""),
                "x-account-id": credentials.get("business_account_id", "")
            })
        elif tool_name == "twitter":
            headers.update({
                "x-api-key": credentials.get("api_key", ""),
                "x-api-secret": credentials.get("api_secret", ""),
                "x-access-token": credentials.get("access_token", ""),
                "x-access-token-secret": credentials.get("access_token_secret", ""),
                "x-bearer-token": credentials.get("bearer_token", "")
            })
        elif tool_name == "facebook":
            headers.update({
                "x-access-token": credentials.get("access_token", ""),
                "x-page-id": credentials.get("page_id", "")
            })
        elif tool_name == "postgresql":
            headers.update({
                "x-host": credentials.get("host", ""),
                "x-port": str(credentials.get("port", "5432")),
                "x-database": credentials.get("database", ""),
                "x-user": credentials.get("username", ""),
                "x-password": credentials.get("password", ""),
                "x-ssl-mode": credentials.get("ssl_mode", "prefer")
            })
        
        return headers

    def _create_default_headers(self, plugin_name: str) -> Dict[str, str]:
        """Create service-specific headers for default system plugins"""
        headers_map = {
            "trend": {},  # No credentials needed for trend plugin
            "mediaengine": {
                "x-falapi-key": os.getenv("FAL_API_KEY"),
                "x-openai-key": os.getenv("OPENAI_API_KEY")
            }
        }
        return headers_map.get(plugin_name, {}) 