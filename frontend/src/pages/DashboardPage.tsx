import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { 
  PlusIcon, 
  BoltIcon, 
  ChatBubbleLeftIcon,
  CogIcon,
  UserGroupIcon,
  ChartBarIcon
} from '@heroicons/react/24/outline';
import { agentsAPI, toolsAPI } from '../lib/api';
import { Agent, Tool } from '../types';
import LoadingSpinner from '../components/LoadingSpinner';
import toast from 'react-hot-toast';

const DashboardPage: React.FC = () => {
  const [stats, setStats] = useState({
    totalAgents: 0,
    activeAgents: 0,
    connectedTools: 0,
    totalChats: 0
  });
  const [recentAgents, setRecentAgents] = useState<Agent[]>([]);
  const [recentTools, setRecentTools] = useState<Tool[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const [agentsResponse, toolsResponse] = await Promise.all([
        agentsAPI.getUserAgents(),
        toolsAPI.getUserTools()
      ]);

      const agents = agentsResponse.agents;
      const tools = toolsResponse.tools;

      // Calculate stats
      setStats({
        totalAgents: agents.length,
        activeAgents: agents.filter(a => a.is_active).length,
        connectedTools: tools.filter(t => t.is_active).length,
        totalChats: agents.length * 5 // Mock data for now
      });

      // Get recent items (last 3)
      setRecentAgents(agents.slice(0, 3));
      setRecentTools(tools.slice(0, 3));

    } catch (error) {
      console.error('Failed to load dashboard data:', error);
      toast.error('Failed to load dashboard');
    } finally {
      setIsLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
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
      {/* Welcome Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Welcome to MCP Agent Studio</h1>
        <p className="text-gray-600 mt-1">Manage your AI agents and MCP tools from your dashboard</p>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Link
          to="/agents/new"
          className="bg-primary-600 hover:bg-primary-700 text-white p-4 rounded-lg shadow transition-colors group"
        >
          <div className="flex items-center">
            <PlusIcon className="w-8 h-8 mr-3" />
            <div>
              <h3 className="font-semibold">Create Agent</h3>
              <p className="text-primary-100 text-sm">Build a new AI agent</p>
            </div>
          </div>
        </Link>

        <Link
          to="/tools"
          className="bg-green-600 hover:bg-green-700 text-white p-4 rounded-lg shadow transition-colors group"
        >
          <div className="flex items-center">
            <BoltIcon className="w-8 h-8 mr-3" />
            <div>
              <h3 className="font-semibold">Connect Tools</h3>
              <p className="text-green-100 text-sm">Add MCP tools</p>
            </div>
          </div>
        </Link>

        <Link
          to="/agents"
          className="bg-blue-600 hover:bg-blue-700 text-white p-4 rounded-lg shadow transition-colors group"
        >
          <div className="flex items-center">
            <UserGroupIcon className="w-8 h-8 mr-3" />
            <div>
              <h3 className="font-semibold">View Agents</h3>
              <p className="text-blue-100 text-sm">Manage all agents</p>
            </div>
          </div>
        </Link>

        <div className="bg-purple-600 text-white p-4 rounded-lg shadow">
          <div className="flex items-center">
            <ChartBarIcon className="w-8 h-8 mr-3" />
            <div>
              <h3 className="font-semibold">Analytics</h3>
              <p className="text-purple-100 text-sm">Coming soon</p>
            </div>
          </div>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-3 bg-primary-100 rounded-lg">
              <UserGroupIcon className="w-8 h-8 text-primary-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Agents</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.totalAgents}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-3 bg-green-100 rounded-lg">
              <UserGroupIcon className="w-8 h-8 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Active Agents</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.activeAgents}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-3 bg-blue-100 rounded-lg">
              <BoltIcon className="w-8 h-8 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Connected Tools</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.connectedTools}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-3 bg-purple-100 rounded-lg">
              <ChatBubbleLeftIcon className="w-8 h-8 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Chats</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.totalChats}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Agents */}
        <div className="bg-white rounded-lg shadow">
          <div className="px-6 py-4 border-b border-gray-200">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-medium text-gray-900">Recent Agents</h3>
              <Link
                to="/agents"
                className="text-sm text-primary-600 hover:text-primary-700"
              >
                View all
              </Link>
            </div>
          </div>
          
          <div className="p-6">
            {recentAgents.length === 0 ? (
              <div className="text-center py-8">
                <UserGroupIcon className="mx-auto h-12 w-12 text-gray-400" />
                <h4 className="mt-2 text-sm font-medium text-gray-900">No agents yet</h4>
                <p className="mt-1 text-sm text-gray-500">Create your first AI agent to get started.</p>
                <Link
                  to="/agents/new"
                  className="mt-3 inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-primary-600 bg-primary-100 hover:bg-primary-200"
                >
                  <PlusIcon className="w-4 h-4 mr-1" />
                  Create Agent
                </Link>
              </div>
            ) : (
              <div className="space-y-4">
                {recentAgents.map((agent) => (
                  <div key={agent.id} className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <div className="w-8 h-8 bg-primary-600 rounded-full flex items-center justify-center">
                        <span className="text-white text-xs font-medium">
                          {agent.name.charAt(0).toUpperCase()}
                        </span>
                      </div>
                      <div>
                        <Link
                          to={`/agents/${agent.id}`}
                          className="text-sm font-medium text-gray-900 hover:text-primary-600"
                        >
                          {agent.name}
                        </Link>
                        <p className="text-xs text-gray-500">
                          {formatDate(agent.created_at)}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
                        agent.is_active 
                          ? 'bg-green-100 text-green-800'
                          : 'bg-gray-100 text-gray-800'
                      }`}>
                        {agent.is_active ? 'Active' : 'Inactive'}
                      </span>
                      <Link
                        to={`/agents/${agent.id}/multi-chat`}
                        className="text-primary-600 hover:text-primary-800"
                        title="Chat with agent"
                      >
                        <ChatBubbleLeftIcon className="w-4 h-4" />
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Recent Tools */}
        <div className="bg-white rounded-lg shadow">
          <div className="px-6 py-4 border-b border-gray-200">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-medium text-gray-900">Connected Tools</h3>
              <Link
                to="/tools"
                className="text-sm text-primary-600 hover:text-primary-700"
              >
                View all
              </Link>
            </div>
          </div>
          
          <div className="p-6">
            {recentTools.length === 0 ? (
              <div className="text-center py-8">
                <CogIcon className="mx-auto h-12 w-12 text-gray-400" />
                <h4 className="mt-2 text-sm font-medium text-gray-900">No tools connected</h4>
                <p className="mt-1 text-sm text-gray-500">Connect MCP tools to enhance your agents.</p>
                <Link
                  to="/tools"
                  className="mt-3 inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-primary-600 bg-primary-100 hover:bg-primary-200"
                >
                  <BoltIcon className="w-4 h-4 mr-1" />
                  Connect Tools
                </Link>
              </div>
            ) : (
              <div className="space-y-4">
                {recentTools.map((tool) => (
                  <div key={tool.id} className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <div className={`w-3 h-3 rounded-full ${tool.is_active ? 'bg-green-400' : 'bg-gray-400'}`} />
                      <div>
                        <p className="text-sm font-medium text-gray-900 capitalize">
                          {tool.tool_name}
                        </p>
                        <p className="text-xs text-gray-500">
                          {tool.connection_name || 'No connection name'}
                        </p>
                      </div>
                    </div>
                    <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800 capitalize">
                      {tool.auth_type.replace('_', ' ')}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Getting Started */}
      {stats.totalAgents === 0 && (
        <div className="bg-blue-50 rounded-lg p-6">
          <div className="flex">
            <div className="flex-shrink-0">
              <div className="flex items-center justify-center h-8 w-8 rounded-md bg-blue-500 text-white">
                <BoltIcon className="h-5 w-5" />
              </div>
            </div>
            <div className="ml-3">
              <h3 className="text-sm font-medium text-blue-800">
                Welcome to AI Content Studio!
              </h3>
              <div className="mt-2 text-sm text-blue-700">
                <p>Get started by following these steps:</p>
                <ol className="mt-2 ml-4 list-decimal space-y-1">
                  <li>Connect your first MCP tool (WooCommerce, Instagram, etc.)</li>
                  <li>Create an AI agent and configure its behavior</li>
                  <li>Start chatting with your agent to test its capabilities</li>
                </ol>
              </div>
              <div className="mt-4">
                <div className="-mx-2 -my-1.5 flex">
                  <Link
                    to="/tools"
                    className="bg-blue-500 hover:bg-blue-600 text-white px-3 py-2 rounded-md text-sm font-medium mr-3"
                  >
                    Connect Your First Tool
                  </Link>
                  <Link
                    to="/agents/new"
                    className="bg-white hover:bg-blue-50 text-blue-600 px-3 py-2 rounded-md text-sm font-medium border border-blue-300"
                  >
                    Create Agent
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DashboardPage; 