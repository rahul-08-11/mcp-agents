import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeftIcon, PlusIcon } from '@heroicons/react/24/outline';
import { agentsAPI, toolsAPI } from '../lib/api';
import { Tool, CreateAgentRequest } from '../types';
import LoadingSpinner from '../components/LoadingSpinner';
import toast from 'react-hot-toast';

const CreateAgentPage: React.FC = () => {
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);
  const [tools, setTools] = useState<Tool[]>([]);
  const [loadingTools, setLoadingTools] = useState(true);

  const [formData, setFormData] = useState<CreateAgentRequest>({
    name: '',
    description: '',
    system_prompt: '',
    tool_ids: []
  });

  const [errors, setErrors] = useState<Record<string, string>>({});

  useEffect(() => {
    loadTools();
  }, []);

  const loadTools = async () => {
    try {
      const response = await toolsAPI.getUserTools();
      setTools(response.tools.filter(tool => tool.is_active));
    } catch (error) {
      console.error('Failed to load tools:', error);
      toast.error('Failed to load available tools');
    } finally {
      setLoadingTools(false);
    }
  };

  const handleChange = (field: keyof CreateAgentRequest, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    // Clear error when user starts typing
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: '' }));
    }
  };

  const handleToolToggle = (toolId: string) => {
    setFormData(prev => ({
      ...prev,
      tool_ids: prev.tool_ids.includes(toolId)
        ? prev.tool_ids.filter(id => id !== toolId)
        : [...prev.tool_ids, toolId]
    }));
  };

  const validateForm = () => {
    const newErrors: Record<string, string> = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Agent name is required';
    } else if (formData.name.length < 2) {
      newErrors.name = 'Agent name must be at least 2 characters';
    }

    if (!formData.system_prompt.trim()) {
      newErrors.system_prompt = 'System prompt is required';
    } else if (formData.system_prompt.length < 20) {
      newErrors.system_prompt = 'System prompt must be at least 20 characters';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      toast.error('Please fix the errors in the form');
      return;
    }

    setIsLoading(true);
    
    try {
      const agent = await agentsAPI.createAgent(formData);
      toast.success('Agent created successfully!');
      navigate(`/agents/${agent.id}`);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to create agent');
    } finally {
      setIsLoading(false);
    }
  };

  const defaultPrompts = [
    "You are a helpful AI assistant that provides clear, accurate, and useful information to users.",
    "You are a creative writing assistant that helps users brainstorm ideas, improve their writing, and overcome writer's block.",
    "You are a technical expert that helps with programming, troubleshooting, and explaining complex technical concepts.",
    "You are a business advisor that provides insights on strategy, market analysis, and operational improvements."
  ];

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-6">
        <button
          onClick={() => navigate('/agents')}
          className="inline-flex items-center text-sm text-gray-500 hover:text-gray-700 mb-4"
        >
          <ArrowLeftIcon className="w-4 h-4 mr-1" />
          Back to Agents
        </button>
        
        <h1 className="text-2xl font-bold text-gray-900">Create New Agent</h1>
        <p className="text-gray-600 mt-1">Configure your AI agent with custom settings and tools</p>
      </div>

      <div className="bg-white shadow rounded-lg p-6">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Agent Name */}
          <div>
            <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-2">
              Agent Name *
            </label>
            <input
              type="text"
              id="name"
              value={formData.name}
              onChange={(e) => handleChange('name', e.target.value)}
              className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 ${
                errors.name ? 'border-red-300' : 'border-gray-300'
              }`}
              placeholder="e.g., Marketing Assistant, Code Helper"
            />
            {errors.name && <p className="mt-1 text-sm text-red-600">{errors.name}</p>}
          </div>

          {/* Description */}
          <div>
            <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-2">
              Description (Optional)
            </label>
            <textarea
              id="description"
              rows={3}
              value={formData.description}
              onChange={(e) => handleChange('description', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              placeholder="Brief description of what this agent does..."
            />
          </div>

          {/* System Prompt */}
          <div>
            <label htmlFor="system_prompt" className="block text-sm font-medium text-gray-700 mb-2">
              System Prompt *
            </label>
            <textarea
              id="system_prompt"
              rows={4}
              value={formData.system_prompt}
              onChange={(e) => handleChange('system_prompt', e.target.value)}
              className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 ${
                errors.system_prompt ? 'border-red-300' : 'border-gray-300'
              }`}
              placeholder="Define how your agent should behave and respond..."
            />
            {errors.system_prompt && <p className="mt-1 text-sm text-red-600">{errors.system_prompt}</p>}
            
            {/* Prompt Suggestions */}
            <div className="mt-2">
              <p className="text-xs text-gray-500 mb-2">Quick templates:</p>
              <div className="flex flex-wrap gap-2">
                {defaultPrompts.map((prompt, index) => (
                  <button
                    key={index}
                    type="button"
                    onClick={() => handleChange('system_prompt', prompt)}
                    className="text-xs px-2 py-1 bg-gray-100 hover:bg-gray-200 rounded text-gray-700 transition-colors"
                  >
                    Template {index + 1}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* MCP Tools Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              MCP Tools (Optional)
            </label>
            <p className="text-sm text-gray-500 mb-3">
              Select tools to give your agent additional capabilities
            </p>

            {loadingTools ? (
              <div className="flex items-center justify-center py-4">
                <LoadingSpinner size="sm" />
                <span className="ml-2 text-sm text-gray-500">Loading tools...</span>
              </div>
            ) : tools.length === 0 ? (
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
                {tools.map((tool) => (
                  <label
                    key={tool.id}
                    className="flex items-center p-3 border border-gray-200 rounded-lg hover:bg-gray-50 cursor-pointer"
                  >
                    <input
                      type="checkbox"
                      checked={formData.tool_ids.includes(tool.id)}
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

            {formData.tool_ids.length > 0 && (
              <p className="mt-2 text-sm text-gray-600">
                {formData.tool_ids.length} tool{formData.tool_ids.length !== 1 ? 's' : ''} selected
              </p>
            )}
          </div>

          {/* Submit Buttons */}
          <div className="flex space-x-3 pt-6 border-t border-gray-200">
            <button
              type="button"
              onClick={() => navigate('/agents')}
              className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-gray-500"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isLoading}
              className="flex-1 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? (
                <div className="flex items-center justify-center">
                  <LoadingSpinner size="sm" />
                  <span className="ml-2">Creating...</span>
                </div>
              ) : (
                'Create Agent'
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CreateAgentPage; 