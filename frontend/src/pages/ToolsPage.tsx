import React, { useState, useEffect } from 'react';
import { PlusIcon, CogIcon, TrashIcon } from '@heroicons/react/24/outline';
import { toolsAPI } from '../lib/api';
import { Tool, AvailableTool, CreateToolRequest } from '../types';
import LoadingSpinner from '../components/LoadingSpinner';
import toast from 'react-hot-toast';

const ToolsPage: React.FC = () => {
  const [tools, setTools] = useState<Tool[]>([]);
  const [availableTools, setAvailableTools] = useState<AvailableTool[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const [selectedTool, setSelectedTool] = useState<AvailableTool | null>(null);

  // Form state
  const [formData, setFormData] = useState<CreateToolRequest>({
    tool_name: '',
    connection_name: '',
    auth_type: 'api_key',
    credentials: {},
    metadata: {}
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [userToolsResponse, availableToolsResponse] = await Promise.all([
        toolsAPI.getUserTools(),
        toolsAPI.getAvailableTools()
      ]);
      setTools(userToolsResponse.tools);
      setAvailableTools(availableToolsResponse);
    } catch (error) {
      toast.error('Failed to load tools');
      console.error('Failed to load tools:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleToolSelect = (tool: AvailableTool) => {
    setSelectedTool(tool);
    setFormData(prev => ({
      ...prev,
      tool_name: tool.tool_name,
      auth_type: tool.auth_type,
      connection_name: '',
      credentials: {}
    }));
    setShowAddForm(true);
  };

  const handleCredentialChange = (field: string, value: string) => {
    setFormData(prev => ({
      ...prev,
      credentials: {
        ...prev.credentials,
        [field]: value
      }
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!formData.connection_name.trim()) {
      toast.error('Connection name is required');
      return;
    }

    try {
      const newTool = await toolsAPI.createTool(formData);
      setTools(prev => [...prev, newTool]);
      setShowAddForm(false);
      setSelectedTool(null);
      setFormData({
        tool_name: '',
        connection_name: '',
        auth_type: 'api_key',
        credentials: {},
        metadata: {}
      });
      toast.success('Tool connected successfully!');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to connect tool');
    }
  };

  const handleDelete = async (toolId: string) => {
    if (!window.confirm('Are you sure you want to disconnect this tool?')) return;

    try {
      await toolsAPI.deleteTool(toolId);
      setTools(prev => prev.filter(t => t.id !== toolId));
      toast.success('Tool disconnected successfully');
    } catch (error) {
      toast.error('Failed to disconnect tool');
    }
  };

  const toggleToolStatus = async (tool: Tool) => {
    try {
      if (tool.is_active) {
        await toolsAPI.deactivateTool(tool.id);
        toast.success('Tool deactivated');
      } else {
        await toolsAPI.activateTool(tool.id);
        toast.success('Tool activated');
      }
      loadData(); // Refresh the list
    } catch (error) {
      toast.error('Failed to update tool status');
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">MCP Tools</h1>
          <p className="text-gray-600 mt-1">Connect and manage your Model Context Protocol tools</p>
        </div>
        <button
          onClick={() => setShowAddForm(true)}
          className="inline-flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
        >
          <PlusIcon className="w-5 h-5 mr-2" />
          Connect Tool
        </button>
      </div>

      {/* Connected Tools List */}
      <div className="bg-white shadow rounded-lg overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-medium text-gray-900">Connected Tools ({tools.length})</h3>
        </div>
        
        {tools.length === 0 ? (
          <div className="text-center py-12">
            <CogIcon className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-sm font-medium text-gray-900">No tools connected</h3>
            <p className="mt-1 text-sm text-gray-500">Get started by connecting your first MCP tool.</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {tools.map((tool) => (
              <div key={tool.id} className="px-6 py-4 flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <div className={`w-3 h-3 rounded-full ${tool.is_active ? 'bg-green-400' : 'bg-gray-400'}`} />
                  <div>
                    <h4 className="text-sm font-medium text-gray-900 capitalize">
                      {tool.tool_name}
                    </h4>
                    <p className="text-sm text-gray-500">
                      {tool.connection_name || 'No connection name'}
                    </p>
                  </div>
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800 capitalize">
                    {tool.auth_type.replace('_', ' ')}
                  </span>
                </div>
                
                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => toggleToolStatus(tool)}
                    className={`px-3 py-1 rounded-md text-xs font-medium ${
                      tool.is_active 
                        ? 'bg-green-100 text-green-800 hover:bg-green-200'
                        : 'bg-gray-100 text-gray-800 hover:bg-gray-200'
                    }`}
                  >
                    {tool.is_active ? 'Active' : 'Inactive'}
                  </button>
                  <button
                    onClick={() => handleDelete(tool.id)}
                    className="text-red-600 hover:text-red-800"
                  >
                    <TrashIcon className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Add Tool Modal */}
      {showAddForm && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-full max-w-md shadow-lg rounded-md bg-white">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-lg font-medium text-gray-900">
                {selectedTool ? `Connect ${selectedTool.display_name}` : 'Select a Tool'}
              </h3>
              <button
                onClick={() => {
                  setShowAddForm(false);
                  setSelectedTool(null);
                }}
                className="text-gray-400 hover:text-gray-600"
              >
                ×
              </button>
            </div>

            {!selectedTool ? (
              // Tool Selection
              <div className="space-y-3">
                <p className="text-sm text-gray-600">Choose a tool to connect:</p>
                {availableTools.map((tool) => (
                  <button
                    key={tool.tool_name}
                    onClick={() => handleToolSelect(tool)}
                    className="w-full text-left p-3 border border-gray-200 rounded-lg hover:border-primary-300 hover:bg-primary-50 transition-colors"
                  >
                    <div className="font-medium text-gray-900">{tool.display_name}</div>
                    <div className="text-sm text-gray-500">{tool.description}</div>
                  </button>
                ))}
              </div>
            ) : (
              // Connection Form
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Connection Name *
                  </label>
                  <input
                    type="text"
                    required
                    value={formData.connection_name}
                    onChange={(e) => setFormData(prev => ({ ...prev, connection_name: e.target.value }))}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                    placeholder="Give this connection a meaningful name"
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    This helps you identify the connection later
                  </p>
                </div>

                {/* Dynamic credential fields */}
                {selectedTool.required_fields.map((field) => (
                  <div key={field}>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      {field.replace(/[_-]/g, ' ').replace(/\b\w/g, l => l.toUpperCase())} *
                    </label>
                    <input
                      type={field.toLowerCase().includes('secret') || field.toLowerCase().includes('key') ? 'password' : 'text'}
                      required
                      value={formData.credentials[field] || ''}
                      onChange={(e) => handleCredentialChange(field, e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder={`Enter your ${field.replace(/[_-]/g, ' ')}`}
                    />
                  </div>
                ))}

                {selectedTool.optional_fields.map((field) => (
                  <div key={field}>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      {field.replace(/[_-]/g, ' ').replace(/\b\w/g, l => l.toUpperCase())} (Optional)
                    </label>
                    <input
                      type={field.toLowerCase().includes('secret') || field.toLowerCase().includes('key') ? 'password' : 'text'}
                      value={formData.credentials[field] || ''}
                      onChange={(e) => handleCredentialChange(field, e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder={`Enter your ${field.replace(/[_-]/g, ' ')}`}
                    />
                  </div>
                ))}

                {selectedTool.setup_instructions && (
                  <div className="bg-blue-50 border border-blue-200 rounded-md p-3">
                    <h4 className="text-sm font-medium text-blue-900 mb-1">Setup Instructions</h4>
                    <p className="text-sm text-blue-700">{selectedTool.setup_instructions}</p>
                  </div>
                )}

                <div className="flex space-x-3 pt-4">
                  <button
                    type="button"
                    onClick={() => {
                      setShowAddForm(false);
                      setSelectedTool(null);
                    }}
                    className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-md hover:bg-gray-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="flex-1 px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700"
                  >
                    Connect Tool
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default ToolsPage; 