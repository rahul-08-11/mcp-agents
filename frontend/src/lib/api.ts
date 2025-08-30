import axios from 'axios';
import {
  User,
  LoginRequest,
  SignupRequest,
  AuthResponse,
  Tool,
  Agent,
  AgentWithTools,
  CreateAgentRequest,
  UpdateAgentRequest,
  CreateToolRequest,
  UpdateToolRequest,
  ChatMessage,
  ChatResponse,
  ToolsListResponse,
  AgentsListResponse,
  AvailableTool,
  ChatSession,
  ChatSessionListResponse
} from '../types';

const BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  login: async (credentials: LoginRequest): Promise<AuthResponse> => {
    const formData = new FormData();
    formData.append('username', credentials.email);
    formData.append('password', credentials.password);
    
    const response = await api.post('/api/v1/users/token', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    return response.data;
  },

  signup: async (userData: SignupRequest): Promise<AuthResponse> => {
    const response = await api.post('/api/v1/users/', userData);
    return response.data;
  },

  getCurrentUser: async (): Promise<User> => {
    const response = await api.get('/api/v1/users/me');
    return response.data;
  },
};

export const toolsAPI = {
  getUserTools: async (): Promise<ToolsListResponse> => {
    const response = await api.get('/api/v1/tools/');
    return response.data;
  },

  getAvailableTools: async (): Promise<AvailableTool[]> => {
    const response = await api.get('/api/v1/tools/available');
    return response.data;
  },

  createTool: async (toolData: CreateToolRequest): Promise<Tool> => {
    const response = await api.post('/api/v1/tools/', toolData);
    return response.data;
  },

  updateTool: async (toolId: string, toolData: UpdateToolRequest): Promise<Tool> => {
    const response = await api.put(`/api/v1/tools/${toolId}`, toolData);
    return response.data;
  },

  deleteTool: async (toolId: string): Promise<void> => {
    await api.delete(`/api/v1/tools/${toolId}`);
  },

  activateTool: async (toolId: string): Promise<Tool> => {
    const response = await api.post(`/api/v1/tools/${toolId}/activate`);
    return response.data;
  },

  deactivateTool: async (toolId: string): Promise<Tool> => {
    const response = await api.post(`/api/v1/tools/${toolId}/deactivate`);
    return response.data;
  },
};

export const agentsAPI = {
  getUserAgents: async (): Promise<AgentsListResponse> => {
    const response = await api.get('/api/v1/agents/');
    return response.data;
  },

  getAgent: async (agentId: string): Promise<AgentWithTools> => {
    const response = await api.get(`/api/v1/agents/${agentId}`);
    return response.data;
  },

  createAgent: async (agentData: CreateAgentRequest): Promise<Agent> => {
    const response = await api.post('/api/v1/agents/', agentData);
    return response.data;
  },

  updateAgent: async (agentId: string, agentData: UpdateAgentRequest): Promise<Agent> => {
    const response = await api.put(`/api/v1/agents/${agentId}`, agentData);
    return response.data;
  },

  deleteAgent: async (agentId: string): Promise<void> => {
    await api.delete(`/api/v1/agents/${agentId}`);
  },

  activateAgent: async (agentId: string): Promise<Agent> => {
    const response = await api.post(`/api/v1/agents/${agentId}/activate`);
    return response.data;
  },

  deactivateAgent: async (agentId: string): Promise<Agent> => {
    const response = await api.post(`/api/v1/agents/${agentId}/deactivate`);
    return response.data;
  },

  chatWithAgent: async (agentId: string, message: ChatMessage): Promise<ChatResponse> => {
    const response = await api.post(`/api/v1/agents/${agentId}/chat`, message);
    return response.data;
  },

  getChatHistory: async (agentId: string, limit: number = 50, offset: number = 0): Promise<any> => {
    const response = await api.get(`/api/v1/agents/${agentId}/chat/history`, {
      params: { limit, offset }
    });
    return response.data;
  },
};

export const chatAPI = {
  // Chat session management
  createChatSession: async (agentId: string, title?: string): Promise<ChatSession> => {
    const response = await api.post(`/api/v1/agents/${agentId}/chats`, {
      title: title || null
    });
    return response.data;
  },

  getChatSessions: async (agentId: string): Promise<ChatSessionListResponse> => {
    const response = await api.get(`/api/v1/agents/${agentId}/chats`);
    return response.data;
  },

  getChatSession: async (agentId: string, chatSessionId: string): Promise<ChatSession> => {
    const response = await api.get(`/api/v1/agents/${agentId}/chats/${chatSessionId}`);
    return response.data;
  },

  updateChatSession: async (agentId: string, chatSessionId: string, title: string): Promise<ChatSession> => {
    const response = await api.put(`/api/v1/agents/${agentId}/chats/${chatSessionId}`, {
      title
    });
    return response.data;
  },

  deleteChatSession: async (agentId: string, chatSessionId: string): Promise<void> => {
    await api.delete(`/api/v1/agents/${agentId}/chats/${chatSessionId}`);
  },

  // Chat messaging
  sendMessage: async (agentId: string, chatSessionId: string, message: ChatMessage): Promise<ChatResponse> => {
    const response = await api.post(`/api/v1/agents/${agentId}/chats/${chatSessionId}/messages`, message);
    return response.data;
  },

  getChatHistory: async (agentId: string, chatSessionId: string, limit: number = 50, offset: number = 0): Promise<any> => {
    const response = await api.get(`/api/v1/agents/${agentId}/chats/${chatSessionId}/messages`, {
      params: { limit, offset }
    });
    return response.data;
  },
}; 