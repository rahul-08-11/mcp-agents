import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, useLocation, Link } from 'react-router-dom';
import { 
  ArrowLeftIcon, 
  ChatBubbleLeftIcon, 
  PencilIcon, 
  CogIcon,
  BoltIcon,
  TrashIcon,
  PlusIcon
} from '@heroicons/react/24/outline';
import { agentsAPI, toolsAPI } from '../lib/api';
import { AgentWithTools, Tool } from '../types';
import LoadingSpinner from '../components/LoadingSpinner';
import toast from 'react-hot-toast';

const AgentDetailPage: React.FC = () => {
  const { id: agentId } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const location = useLocation();
  
  const [agent, setAgent] = useState<AgentWithTools | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isEditing, setIsEditing] = useState(false);
  const [availableTools, setAvailableTools] = useState<Tool[]>([]);
  const [loadingTools, setLoadingTools] = useState(false);
  const [editData, setEditData] = useState({
    name: '',
    description: '',
    system_prompt: '',
    tool_ids: [] as string[]
  });

  useEffect(() => {
    if (agentId) {
      loadAgent();
    }
  }, [agentId]);

  useEffect(() => {
    if (isEditing) {
      loadAvailableTools();
    }
  }, [isEditing]);

  useEffect(() => {
    // Check if we should auto-enter edit mode from navigation state
    if (location.state?.editMode && agent && !isLoading) {
      setIsEditing(true);
      // Clear the state to prevent re-entering edit mode on refresh
      window.history.replaceState({}, document.title, window.location.pathname);
    }
  }, [location.state, agent, isLoading]);

  const loadAgent = async () => {
    if (!agentId) return;
    
    try {
      const agentData = await agentsAPI.getAgent(agentId);
      setAgent(agentData);
      setEditData({
        name: agentData.name,
        description: agentData.description || '',
        system_prompt: agentData.system_prompt || '',
        tool_ids: agentData.tool_ids || []
      });
    } catch (error: any) {
      console.error('Failed to load agent:', error);
      if (error.response?.status === 404) {
        toast.error('Agent not found');
        navigate('/agents');
      } else {
        toast.error('Failed to load agent');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const loadAvailableTools = async () => {
    setLoadingTools(true);
    try {
      const response = await toolsAPI.getUserTools();
      setAvailableTools(response.tools);
    } catch (error: any) {
      console.error('Failed to load tools:', error);
      toast.error('Failed to load available tools');
    } finally {
      setLoadingTools(false);
    }
  };

  const handleEditChange = (field: string, value: string) => {
    setEditData(prev => ({ ...prev, [field]: value }));
  };

  const handleToolToggle = (toolId: string) => {
    setEditData(prev => ({
      ...prev,
      tool_ids: prev.tool_ids.includes(toolId)
        ? prev.tool_ids.filter(id => id !== toolId)
        : [...prev.tool_ids, toolId]
    }));
  };

  const handleEdit = async () => {
    if (!agentId || !agent) return;

    if (!editData.name.trim()) {
      toast.error('Agent name is required');
      return;
    }

    if (!editData.system_prompt.trim()) {
      toast.error('System prompt is required');
      return;
    }

    try {
      const updatedAgent = await agentsAPI.updateAgent(agentId, {
        name: editData.name.trim(),
        description: editData.description.trim() || undefined,
        system_prompt: editData.system_prompt.trim(),
        tool_ids: editData.tool_ids
      });
      
      // Reload the full agent data to get updated tools
      await loadAgent();
      setIsEditing(false);
      toast.success('Agent updated successfully');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to update agent');
    }
  };

  const handleDelete = async () => {
    if (!agentId || !agent) return;

    if (!window.confirm(`Are you sure you want to delete "${agent.name}"? This action cannot be undone.`)) {
      return;
    }

    try {
      await agentsAPI.deleteAgent(agentId);
      toast.success('Agent deleted successfully');
      navigate('/agents');
    } catch (error) {
      toast.error('Failed to delete agent');
    }
  };

  const toggleAgentStatus = async () => {
    if (!agentId || !agent) return;

    try {
      if (agent.is_active) {
        await agentsAPI.deactivateAgent(agentId);
        toast.success('Agent deactivated');
      } else {
        await agentsAPI.activateAgent(agentId);
        toast.success('Agent activated');
      }
      await loadAgent(); // Reload to get updated status
    } catch (error) {
      toast.error(`Failed to ${agent.is_active ? 'deactivate' : 'activate'} agent`);
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  if (!agent) {
    return (
      <div className="text-center py-12">
        <h2 className="text-xl font-semibold text-gray-900">Agent not found</h2>
        <p className="text-gray-600 mt-2">The agent you're looking for doesn't exist or has been deleted.</p>
        <button
          onClick={() => navigate('/agents')}
          className="mt-4 inline-flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
        >
          <ArrowLeftIcon className="w-4 h-4 mr-2" />
          Back to Agents
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <button
            onClick={() => navigate('/agents')}
            className="text-gray-500 hover:text-gray-700"
          >
            <ArrowLeftIcon className="w-5 h-5" />
          </button>
          
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{agent.name}</h1>
            <p className="text-gray-600">{agent.description || 'No description'}</p>
          </div>
        </div>

        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-2">
            <Link
              to={`/agents/${agentId}/multi-chat`}
              className="inline-flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
            >
              <ChatBubbleLeftIcon className="w-4 h-4 mr-2" />
              Multi Chat
            </Link>
            
            <Link
              to={`/agents/${agentId}/chat`}
              className="inline-flex items-center px-3 py-2 border border-primary-300 text-primary-700 rounded-lg hover:bg-primary-50"
            >
              Simple Chat
            </Link>
          </div>
          
          <button
            onClick={() => setIsEditing(!isEditing)}
            className="inline-flex items-center px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50"
          >
            <PencilIcon className="w-4 h-4 mr-2" />
            {isEditing ? 'Cancel Edit' : 'Edit'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Content */}
        <div className="lg:col-span-2 space-y-6">
          {/* Agent Details */}
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-lg font-medium text-gray-900 mb-4">Agent Configuration</h2>
            
            {isEditing ? (
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Name *</label>
                  <input
                    type="text"
                    value={editData.name}
                    onChange={(e) => handleEditChange('name', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                    placeholder="Agent name"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Description</label>
                  <textarea
                    rows={3}
                    value={editData.description}
                    onChange={(e) => handleEditChange('description', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                    placeholder="Brief description of what this agent does..."
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">System Prompt *</label>
                  <textarea
                    rows={6}
                    value={editData.system_prompt}
                    onChange={(e) => handleEditChange('system_prompt', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                    placeholder="Define how your agent should behave and respond..."
                  />
                </div>

                {/* Tool Selection */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    MCP Tools
                  </label>
                  <p className="text-sm text-gray-500 mb-3">
                    Select tools to give your agent additional capabilities
                  </p>

                  {loadingTools ? (
                    <div className="flex items-center justify-center py-4">
                      <LoadingSpinner size="sm" />
                      <span className="ml-2 text-sm text-gray-500">Loading tools...</span>
                    </div>
                  ) : availableTools.length === 0 ? (
                    <div className="bg-gray-50 rounded-lg p-4 text-center">
                      <p className="text-sm text-gray-600">No tools connected yet</p>
                      <button
                        type="button"
                        onClick={() => navigate('/tools')}
                        className="mt-2 inline-flex items-center text-sm text-primary-600 hover:text-primary-700"
                      >
                        <PlusIcon className="w-4 h-4 mr-1" />
                        Connect MCP Tools
                      </button>
                    </div>
                  ) : (
                    <div className="space-y-2 max-h-48 overflow-y-auto">
                      {availableTools.map((tool) => (
                        <label
                          key={tool.id}
                          className="flex items-center p-3 border border-gray-200 rounded-lg hover:bg-gray-50 cursor-pointer"
                        >
                          <input
                            type="checkbox"
                            checked={editData.tool_ids.includes(tool.id)}
                            onChange={() => handleToolToggle(tool.id)}
                            className="h-4 w-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                          />
                          <div className="ml-3 flex-1">
                            <div className="flex items-center">
                              <span className="text-sm font-medium text-gray-900 capitalize">
                                {tool.tool_name}
                              </span>
                              <span className="ml-2 inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                                Active
                              </span>
                            </div>
                            {tool.connection_name && (
                              <p className="text-xs text-gray-500">{tool.connection_name}</p>
                            )}
                          </div>
                        </label>
                      ))}
                    </div>
                  )}

                  {editData.tool_ids.length > 0 && (
                    <p className="mt-2 text-sm text-gray-600">
                      {editData.tool_ids.length} tool{editData.tool_ids.length !== 1 ? 's' : ''} selected
                    </p>
                  )}
                </div>
                
                <div className="flex space-x-3 pt-4 border-t border-gray-200">
                  <button
                    onClick={handleEdit}
                    className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
                  >
                    Save Changes
                  </button>
                  <button
                    onClick={() => {
                      setIsEditing(false);
                      // Reset edit data to current agent data
                      setEditData({
                        name: agent.name,
                        description: agent.description || '',
                        system_prompt: agent.system_prompt || '',
                        tool_ids: agent.tool_ids || []
                      });
                    }}
                    className="px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            ) : (
              <div className="space-y-4">
                <div>
                  <dt className="text-sm font-medium text-gray-500">Name</dt>
                  <dd className="mt-1 text-sm text-gray-900">{agent.name}</dd>
                </div>
                
                {agent.description && (
                  <div>
                    <dt className="text-sm font-medium text-gray-500">Description</dt>
                    <dd className="mt-1 text-sm text-gray-900">{agent.description}</dd>
                  </div>
                )}
                
                <div>
                  <dt className="text-sm font-medium text-gray-500">System Prompt</dt>
                  <dd className="mt-1 text-sm text-gray-900 bg-gray-50 p-3 rounded-lg whitespace-pre-wrap">
                    {agent.system_prompt}
                  </dd>
                </div>
              </div>
            )}
          </div>

          {/* Connected Tools */}
          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Connected Tools</h3>
            
            {agent.tools.length === 0 ? (
              <div className="text-center py-8">
                <CogIcon className="mx-auto h-12 w-12 text-gray-400" />
                <h4 className="mt-2 text-sm font-medium text-gray-900">No tools connected</h4>
                <p className="mt-1 text-sm text-gray-500">
                  This agent doesn't have any MCP tools connected.
                </p>
                <button
                  onClick={() => setIsEditing(true)}
                  className="mt-3 inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-primary-600 bg-primary-100 hover:bg-primary-200"
                >
                  <BoltIcon className="w-4 h-4 mr-1" />
                  Add Tools
                </button>
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {agent.tools.map((tool) => (
                  <div
                    key={tool.id}
                    className="p-4 border border-gray-200 rounded-lg"
                  >
                    <div className="flex items-center justify-between">
                      <h4 className="text-sm font-medium text-gray-900 capitalize">
                        {tool.tool_name}
                      </h4>
                      <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                        Active
                      </span>
                    </div>
                    {tool.connection_name && (
                      <p className="text-sm text-gray-500 mt-1">{tool.connection_name}</p>
                    )}
                    <p className="text-xs text-gray-400 mt-1 capitalize">
                      {tool.auth_type.replace('_', ' ')}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Status Card */}
          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Status</h3>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Status</span>
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                  agent.is_active 
                    ? 'bg-green-100 text-green-800'
                    : 'bg-gray-100 text-gray-800'
                }`}>
                  {agent.is_active ? 'Active' : 'Inactive'}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Connected Tools</span>
                <span className="text-sm font-medium text-gray-900">
                  {agent.tools.length}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Created</span>
                <span className="text-sm text-gray-900">
                  {formatDate(agent.created_at)}
                </span>
              </div>
              
              {agent.updated_at && (
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Last Updated</span>
                  <span className="text-sm text-gray-900">
                    {formatDate(agent.updated_at)}
                  </span>
                </div>
              )}
            </div>
          </div>

          {/* Actions */}
          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Actions</h3>
            <div className="space-y-3">
              <button
                onClick={toggleAgentStatus}
                className={`w-full px-4 py-2 rounded-lg text-sm font-medium ${
                  agent.is_active
                    ? 'bg-orange-100 text-orange-700 hover:bg-orange-200'
                    : 'bg-green-100 text-green-700 hover:bg-green-200'
                }`}
              >
                {agent.is_active ? 'Deactivate Agent' : 'Activate Agent'}
              </button>
              
              <button
                onClick={handleDelete}
                className="w-full px-4 py-2 bg-red-100 text-red-700 rounded-lg text-sm font-medium hover:bg-red-200"
              >
                <TrashIcon className="w-4 h-4 inline mr-2" />
                Delete Agent
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AgentDetailPage; 