import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { 
  PlusIcon, 
  ChatBubbleLeftIcon, 
  EyeIcon, 
  PencilIcon, 
  TrashIcon,
  CogIcon
} from '@heroicons/react/24/outline';
import { agentsAPI } from '../lib/api';
import { Agent } from '../types';
import LoadingSpinner from '../components/LoadingSpinner';
import toast from 'react-hot-toast';

const AgentsPage: React.FC = () => {
  const navigate = useNavigate();
  const [agents, setAgents] = useState<Agent[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadAgents();
  }, []);

  const loadAgents = async () => {
    try {
      const response = await agentsAPI.getUserAgents();
      setAgents(response.agents);
    } catch (error) {
      console.error('Failed to load agents:', error);
      toast.error('Failed to load agents');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDelete = async (agentId: string, agentName: string) => {
    if (!window.confirm(`Are you sure you want to delete "${agentName}"? This action cannot be undone.`)) {
      return;
    }

    try {
      await agentsAPI.deleteAgent(agentId);
      setAgents(prev => prev.filter(agent => agent.id !== agentId));
      toast.success('Agent deleted successfully');
    } catch (error) {
      toast.error('Failed to delete agent');
    }
  };

  const toggleAgentStatus = async (agent: Agent) => {
    try {
      if (agent.is_active) {
        await agentsAPI.deactivateAgent(agent.id);
        toast.success('Agent deactivated');
      } else {
        await agentsAPI.activateAgent(agent.id);
        toast.success('Agent activated');
      }
      loadAgents(); // Refresh the list
    } catch (error) {
      toast.error('Failed to update agent status');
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

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">AI Agents</h1>
          <p className="text-gray-600 mt-1">Create and manage your AI agents</p>
        </div>
        <Link
          to="/agents/new"
          className="inline-flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
        >
          <PlusIcon className="w-5 h-5 mr-2" />
          Create Agent
        </Link>
      </div>

      {/* Empty State */}
      {agents.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg shadow">
          <div className="mx-auto h-12 w-12 text-gray-400">
            <svg fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
            </svg>
          </div>
          <h3 className="mt-2 text-sm font-medium text-gray-900">No agents yet</h3>
          <p className="mt-1 text-sm text-gray-500">Get started by creating your first AI agent.</p>
          <div className="mt-6">
            <Link
              to="/agents/new"
              className="inline-flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
            >
              <PlusIcon className="w-5 h-5 mr-2" />
              Create Agent
            </Link>
          </div>
        </div>
      ) : (
        /* Agents Grid */
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {agents.map((agent) => (
            <div
              key={agent.id}
              className="bg-white overflow-hidden shadow rounded-lg hover:shadow-lg transition-shadow"
            >
              <div className="p-6">
                {/* Agent Header */}
                <div className="flex items-start justify-between">
                  <div className="flex-1 min-w-0">
                    <h3 className="text-lg font-medium text-gray-900 truncate">
                      {agent.name}
                    </h3>
                    {agent.description && (
                      <p className="text-sm text-gray-500 mt-1 line-clamp-2">
                        {agent.description}
                      </p>
                    )}
                  </div>
                  <div className="ml-2 flex-shrink-0">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                      agent.is_active 
                        ? 'bg-green-100 text-green-800'
                        : 'bg-gray-100 text-gray-800'
                    }`}>
                      {agent.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                </div>

                {/* Agent Stats */}
                <div className="mt-4 flex items-center text-sm text-gray-500">
                  <CogIcon className="w-4 h-4 mr-1" />
                  <span>{agent.tool_ids.length} tool{agent.tool_ids.length !== 1 ? 's' : ''}</span>
                  <span className="mx-2">•</span>
                  <span>Created {formatDate(agent.created_at)}</span>
                </div>

                {/* System Prompt Preview */}
                <div className="mt-4 p-3 bg-gray-50 rounded-lg">
                  <p className="text-xs text-gray-600 line-clamp-3">
                    {agent.system_prompt}
                  </p>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="bg-gray-50 px-6 py-3 flex justify-between items-center">
                <div className="flex space-x-2">
                  <Link
                    to={`/agents/${agent.id}/multi-chat`}
                    className="inline-flex items-center p-2 text-primary-600 hover:text-primary-800 hover:bg-primary-50 rounded-lg transition-colors"
                    title="Chat with agent"
                  >
                    <ChatBubbleLeftIcon className="w-4 h-4" />
                  </Link>
                  
                  <Link
                    to={`/agents/${agent.id}`}
                    className="inline-flex items-center p-2 text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors"
                    title="View details"
                  >
                    <EyeIcon className="w-4 h-4" />
                  </Link>

                  <button
                    onClick={() => navigate(`/agents/${agent.id}`, { state: { editMode: true } })}
                    className="inline-flex items-center p-2 text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors"
                    title="Edit agent"
                  >
                    <PencilIcon className="w-4 h-4" />
                  </button>
                </div>

                <div className="flex space-x-2">
                  <button
                    onClick={() => toggleAgentStatus(agent)}
                    className={`px-3 py-1 rounded-md text-xs font-medium ${
                      agent.is_active 
                        ? 'text-orange-700 hover:bg-orange-100'
                        : 'text-green-700 hover:bg-green-100'
                    }`}
                  >
                    {agent.is_active ? 'Deactivate' : 'Activate'}
                  </button>

                  <button
                    onClick={() => handleDelete(agent.id, agent.name)}
                    className="p-1 text-red-600 hover:text-red-800 hover:bg-red-50 rounded transition-colors"
                    title="Delete agent"
                  >
                    <TrashIcon className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Quick Stats */}
      {agents.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Quick Stats</h3>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="text-center p-4 bg-primary-50 rounded-lg">
              <div className="text-2xl font-bold text-primary-600">{agents.length}</div>
              <div className="text-sm text-gray-600">Total Agents</div>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <div className="text-2xl font-bold text-green-600">
                {agents.filter(a => a.is_active).length}
              </div>
              <div className="text-sm text-gray-600">Active Agents</div>
            </div>
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <div className="text-2xl font-bold text-blue-600">
                {agents.reduce((sum, agent) => sum + agent.tool_ids.length, 0)}
              </div>
              <div className="text-sm text-gray-600">Connected Tools</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AgentsPage; 