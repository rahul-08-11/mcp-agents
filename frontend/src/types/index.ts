export interface User {
  id: string;
  email: string;
  is_active: boolean;
  created_at: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface SignupRequest {
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Tool {
  id: string;
  tool_name: string;
  connection_name: string;
  auth_type: string;
  is_active: boolean;
  expires_at?: string;
  created_at: string;
  updated_at?: string;
}

export interface CreateToolRequest {
  tool_name: string;
  connection_name: string;
  auth_type: string;
  credentials: Record<string, any>;
  metadata?: Record<string, any>;
}

export interface UpdateToolRequest {
  connection_name?: string;
  credentials?: Record<string, any>;
  metadata?: Record<string, any>;
}

export interface ToolsListResponse {
  tools: Tool[];
  total: number;
}

export interface AvailableTool {
  tool_name: string;
  display_name: string;
  description: string;
  auth_type: string;
  required_fields: string[];
  optional_fields: string[];
  setup_instructions?: string;
}

export interface Agent {
  id: string;
  name: string;
  description?: string;
  system_prompt: string;
  tool_ids: string[];
  is_active: boolean;
  created_at: string;
  updated_at?: string;
}

export interface AgentWithTools extends Agent {
  tools: Tool[];
}

export interface CreateAgentRequest {
  name: string;
  description?: string;
  system_prompt: string;
  tool_ids: string[];
}

export interface UpdateAgentRequest {
  name?: string;
  description?: string;
  system_prompt?: string;
  tool_ids?: string[];
}

export interface AgentsListResponse {
  agents: Agent[];
  total: number;
}

export interface ChatMessage {
  message: string;
  image_urls?: string[];
}

export interface ChatResponse {
  response: string;
  usage?: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
}

export interface ChatHistoryMessage {
  content: string;
  sender: 'user' | 'agent';
  timestamp?: string;
  images?: string[];
}

export interface ChatHistoryResponse {
  messages: ChatHistoryMessage[];
  total_count: number;
  has_more: boolean;
}

// New types for multi-chat session management
export interface ChatSession {
  id: string;
  user_id: string;
  agent_id: string;
  chat_id: string;
  title?: string;
  created_at?: Date;
  updated_at?: Date;
}

export interface ChatSessionListResponse {
  sessions: ChatSession[];
  total: number;
}

export interface SessionMessage extends Message {
  sessionId: string;
}

export interface Message {
  id: string;
  content: string;
  sender: 'user' | 'agent';
  timestamp: Date;
  isLoading?: boolean;
  images?: string[];
}

export interface ApiError {
  detail: string;
} 