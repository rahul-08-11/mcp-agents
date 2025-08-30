import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  ArrowLeftIcon, 
  PaperAirplaneIcon, 
  PhotoIcon,
  XMarkIcon,
  LinkIcon,
  ArrowDownIcon
} from '@heroicons/react/24/outline';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { agentsAPI } from '../lib/api';
import { storageService } from '../lib/storageService';
import { AgentWithTools, ChatMessage, ChatHistoryMessage, ChatHistoryResponse } from '../types';
import { useAuth } from '../context/AuthContext';
import LoadingSpinner from '../components/LoadingSpinner';
import toast from 'react-hot-toast';

interface Message {
  id: string;
  content: string;
  sender: 'user' | 'agent';
  timestamp: Date;
  isLoading?: boolean;
  images?: string[];
}

const ChatPage: React.FC = () => {
  const { id: agentId } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messagesContainerRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const lastMessageCountRef = useRef(0);
  
  const [agent, setAgent] = useState<AgentWithTools | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [isSending, setIsSending] = useState(false);
  const [selectedImages, setSelectedImages] = useState<File[]>([]);
  const [imagePreviewUrls, setImagePreviewUrls] = useState<string[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  
  // Pagination states
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);
  const [hasMoreHistory, setHasMoreHistory] = useState(true);
  const [historyOffset, setHistoryOffset] = useState(0);
  const [showScrollToBottom, setShowScrollToBottom] = useState(false);
  const [isUserScrolling, setIsUserScrolling] = useState(false);

  // Improved scroll management
  const scrollToBottom = useCallback((smooth: boolean = true) => {
    if (messagesEndRef.current && !isUserScrolling) {
      messagesEndRef.current.scrollIntoView({ 
        behavior: smooth ? 'smooth' : 'auto',
        block: 'end'
      });
    }
  }, [isUserScrolling]);

  // Check if user is near bottom of chat
  const checkScrollPosition = useCallback(() => {
    if (messagesContainerRef.current) {
      const { scrollTop, scrollHeight, clientHeight } = messagesContainerRef.current;
      const isNearBottom = scrollHeight - scrollTop - clientHeight < 100;
      setShowScrollToBottom(!isNearBottom);
      
      // Reset user scrolling flag when near bottom
      if (isNearBottom) {
        setIsUserScrolling(false);
      }
    }
  }, []);

  // Handle scroll events
  const handleScroll = useCallback(() => {
    setIsUserScrolling(true);
    checkScrollPosition();
    
    // Reset scrolling flag after a delay
    setTimeout(() => {
      checkScrollPosition();
    }, 1000);
  }, [checkScrollPosition]);

  useEffect(() => {
    if (agentId) {
      loadAgent();
      loadChatHistory(0, true);
    }
  }, [agentId]);

  // Only auto-scroll when new messages are added and user isn't manually scrolling
  useEffect(() => {
    if (messages.length > lastMessageCountRef.current && !isUserScrolling) {
      // Small delay to ensure DOM is updated
      setTimeout(() => scrollToBottom(true), 100);
    }
    lastMessageCountRef.current = messages.length;
  }, [messages.length, scrollToBottom, isUserScrolling]);

  useEffect(() => {
    const urls = selectedImages.map(file => URL.createObjectURL(file));
    setImagePreviewUrls(urls);

    return () => {
      imagePreviewUrls.forEach(url => URL.revokeObjectURL(url));
    };
  }, [selectedImages]);

  // Add scroll event listener
  useEffect(() => {
    const container = messagesContainerRef.current;
    if (container) {
      container.addEventListener('scroll', handleScroll);
      return () => container.removeEventListener('scroll', handleScroll);
    }
  }, [handleScroll]);

  const loadAgent = async () => {
    if (!agentId) return;
    
    try {
      const agentData = await agentsAPI.getAgent(agentId);
      setAgent(agentData);
    } catch (error: any) {
      console.error('Failed to load agent:', error);
      toast.error('Failed to load agent');
      navigate('/agents');
    } finally {
      setIsLoading(false);
    }
  };

  const loadChatHistory = async (offset: number = 0, isInitial: boolean = false) => {
    if (!agentId || isLoadingHistory) return;

    setIsLoadingHistory(true);
    try {
      const historyResponse: ChatHistoryResponse = await agentsAPI.getChatHistory(agentId, 50, offset);
      
      if (isInitial) {
        const historyMessages: Message[] = historyResponse.messages.map((msg, index) => ({
          id: `history-${offset}-${index}`,
          content: msg.content,
          sender: msg.sender,
          timestamp: msg.timestamp ? new Date(msg.timestamp) : new Date(),
          images: msg.images
        }));

        setMessages(historyMessages);
        setHasMoreHistory(historyResponse.has_more);
        setHistoryOffset(offset + historyResponse.messages.length);

        if (historyMessages.length === 0 && agent) {
          setMessages([
            {
              id: 'welcome',
              content: `Hello! I'm **${agent.name}**. ${agent.description || "I'm here to help you."} How can I assist you today?`,
              sender: 'agent',
              timestamp: new Date()
            }
          ]);
        }
      } else {
        const historyMessages: Message[] = historyResponse.messages.map((msg, index) => ({
          id: `history-${offset}-${index}`,
          content: msg.content,
          sender: msg.sender,
          timestamp: msg.timestamp ? new Date(msg.timestamp) : new Date(),
          images: msg.images
        }));

        const container = messagesContainerRef.current;
        const previousScrollHeight = container?.scrollHeight || 0;

        setMessages(prev => [...historyMessages, ...prev]);
        setHasMoreHistory(historyResponse.has_more);
        setHistoryOffset(offset + historyResponse.messages.length);

        setTimeout(() => {
          if (container) {
            container.scrollTop = container.scrollHeight - previousScrollHeight;
          }
        }, 0);
      }
    } catch (error: any) {
      console.error('Failed to load chat history:', error);
      if (isInitial && agent) {
        setMessages([
          {
            id: 'welcome',
            content: `Hello! I'm **${agent.name}**. ${agent.description || "I'm here to help you."} How can I assist you today?`,
            sender: 'agent',
            timestamp: new Date()
          }
        ]);
      }
    } finally {
      setIsLoadingHistory(false);
    }
  };

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);
    if (files.length > 5) {
      toast.error('Maximum 5 images allowed');
      return;
    }
    setSelectedImages(files);
  };

  const removeImage = (index: number) => {
    setSelectedImages(prev => prev.filter((_, i) => i !== index));
  };

  const uploadImages = async (files: File[]): Promise<string[]> => {
    if (!user?.id) return [];

    const uploadPromises = files.map(file => storageService.uploadFile(file, user.id));
    try {
      const uploadedUrls = await Promise.all(uploadPromises);
      return uploadedUrls;
    } catch (error) {
      console.error('Failed to upload images:', error);
      toast.error('Failed to upload images');
      return [];
    }
  };

  const sendMessage = async () => {
    if (!inputMessage.trim() && selectedImages.length === 0) return;
    if (!agentId || isSending) return;

    const messageContent = inputMessage.trim();
    const imagesToUpload = [...selectedImages];

    // Clear input immediately for better UX
    setInputMessage('');
    setSelectedImages([]);

    setIsSending(true);
    setIsUploading(imagesToUpload.length > 0);

    try {
      let uploadedImageUrls: string[] = [];
      if (imagesToUpload.length > 0) {
        uploadedImageUrls = await uploadImages(imagesToUpload);
      }

      const userMessage: Message = {
        id: `user-${Date.now()}`,
        content: messageContent,
        sender: 'user',
        timestamp: new Date(),
        images: uploadedImageUrls.length > 0 ? uploadedImageUrls : undefined
      };

      const loadingMessage: Message = {
        id: `loading-${Date.now()}`,
        content: 'Thinking...',
        sender: 'agent',
        timestamp: new Date(),
        isLoading: true
      };

      // Add messages optimistically
      setMessages(prev => [...prev, userMessage, loadingMessage]);
      setIsUploading(false);

      const chatRequest: ChatMessage = {
        message: messageContent,
        image_urls: uploadedImageUrls
      };

      const response = await agentsAPI.chatWithAgent(agentId, chatRequest);

      // Replace loading message with response
      setMessages(prev => prev.map(msg => 
        msg.id === loadingMessage.id 
          ? { ...msg, content: response.response, isLoading: false, id: `agent-${Date.now()}` }
          : msg
      ));

    } catch (error: any) {
      console.error('Failed to send message:', error);
      toast.error(error.response?.data?.detail || 'Failed to send message');
      
      // Remove loading message on error
      setMessages(prev => prev.filter(msg => !msg.isLoading));
    } finally {
      setIsSending(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  // Helper functions for message rendering
  const isImageUrl = (url: string): boolean => {
    // Handle data URLs
    if (url.startsWith('data:image/')) {
      return true;
    }

    // Clean URL by removing query parameters and fragments
    const cleanUrl = url.split('?')[0].split('#')[0].toLowerCase();
    
    // Check for common image file extensions
    const imageExtensions = /\.(jpg|jpeg|png|gif|webp|bmp|svg|ico|tiff|tif|avif|heic|heif)$/i;
    if (imageExtensions.test(cleanUrl)) {
      return true;
    }

    // Check for common image hosting domains
    const imageHosts = [
      'imgur.com',
      'i.imgur.com',
      'images.unsplash.com',
      'unsplash.com',
      'pixabay.com',
      'pexels.com',
      'flickr.com',
      'cloudinary.com',
      'amazonaws.com',
      'googleusercontent.com',
      'wikimedia.org',
      'githubusercontent.com',
      'cdn.',
      'images.',
      'img.',
      'photo.',
      'pics.',
      'media.'
    ];

    try {
      const urlObj = new URL(url);
      const hostname = urlObj.hostname.toLowerCase();
      
      // Check if URL contains image-related keywords in path
      const hasImagePath = /\/(image|img|photos?|pics?|media|assets|uploads|gallery)/i.test(urlObj.pathname);
      
      // Check if hostname matches known image hosts or has image-related subdomains
      const isImageHost = imageHosts.some(host => 
        hostname.includes(host) || hostname.startsWith(host)
      );

      return isImageHost || hasImagePath;
    } catch {
      return false;
    }
  };

  const extractUrls = (text: string): string[] => {
    // Enhanced URL regex that handles more edge cases
    const urlRegex = /(https?:\/\/(?:[-\w.])+(?:\:[0-9]+)?(?:\/(?:[\w\/_.])*)?(?:\?(?:[\w&=%.])*)?(?:\#(?:[\w.])*)?)/g;
    return text.match(urlRegex) || [];
  };

  const renderMessageContent = (message: Message) => {
    if (message.isLoading) {
      return (
        <div className="flex items-center space-x-2">
          <LoadingSpinner size="sm" />
          <span className="text-sm opacity-75">Thinking...</span>
        </div>
      );
    }

    return (
      <div className="space-y-3">
        {message.images && message.images.length > 0 && (
          <div className="grid grid-cols-2 gap-2 max-w-md">
            {message.images.map((imageUrl, index) => (
              <img
                key={index}
                src={imageUrl}
                alt={`Uploaded image ${index + 1}`}
                className="rounded-lg w-full h-32 object-cover cursor-pointer hover:opacity-90 transition-opacity shadow-sm"
                onClick={() => window.open(imageUrl, '_blank')}
              />
            ))}
          </div>
        )}

        <div className={`prose prose-sm max-w-none ${message.sender === 'user' ? 'prose-invert' : 'prose-gray'}`}>
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            components={{
              img: ({ node, ...props }) => (
                <div className="relative inline-block my-2">
                  <img
                    {...props}
                    className="rounded-lg max-w-full h-auto cursor-pointer hover:opacity-90 transition-opacity shadow-sm"
                    onClick={() => window.open(props.src, '_blank')}
                    onError={(e) => {
                      const target = e.currentTarget;
                      target.style.display = 'none';
                      const fallback = target.nextElementSibling as HTMLElement;
                      if (fallback) {
                        fallback.style.display = 'flex';
                      }
                    }}
                    onLoad={(e) => {
                      const target = e.currentTarget;
                      const loading = target.parentElement?.querySelector('.loading-indicator') as HTMLElement;
                      if (loading) {
                        loading.style.display = 'none';
                      }
                    }}
                  />
                  <div className="loading-indicator absolute inset-0 flex items-center justify-center bg-gray-100 rounded-lg">
                    <LoadingSpinner size="sm" />
                  </div>
                  <div 
                    className="hidden items-center justify-center bg-gray-100 rounded-lg h-32 text-gray-500 text-sm"
                    style={{ display: 'none' }}
                  >
                    <div className="text-center p-4">
                      <LinkIcon className="w-6 h-6 mx-auto mb-2 opacity-50" />
                      <p>Image failed to load</p>
                      <button
                        onClick={() => window.open(props.src || '', '_blank')}
                        className="text-blue-500 hover:text-blue-600 text-xs mt-1 underline"
                      >
                        View original link
                      </button>
                    </div>
                  </div>
                </div>
              ),
              a: ({ node, ...props }) => {
                // Check if this link is pointing to an image
                const href = props.href || '';
                if (href && isImageUrl(href)) {
                  return (
                    <div className="relative inline-block my-2">
                      <img
                        src={href}
                        alt={props.children?.toString() || 'Image'}
                        className="rounded-lg max-w-full h-auto cursor-pointer hover:opacity-90 transition-opacity shadow-sm"
                        onClick={() => window.open(href, '_blank')}
                        onError={(e) => {
                          const target = e.currentTarget;
                          target.style.display = 'none';
                          const fallback = target.nextElementSibling as HTMLElement;
                          if (fallback) {
                            fallback.style.display = 'flex';
                          }
                        }}
                        onLoad={(e) => {
                          const target = e.currentTarget;
                          const loading = target.parentElement?.querySelector('.loading-indicator') as HTMLElement;
                          if (loading) {
                            loading.style.display = 'none';
                          }
                        }}
                      />
                      <div className="loading-indicator absolute inset-0 flex items-center justify-center bg-gray-100 rounded-lg">
                        <LoadingSpinner size="sm" />
                      </div>
                      <div 
                        className="hidden items-center justify-center bg-gray-100 rounded-lg h-32 text-gray-500 text-sm"
                        style={{ display: 'none' }}
                      >
                        <div className="text-center p-4">
                          <LinkIcon className="w-6 h-6 mx-auto mb-2 opacity-50" />
                          <p>Image failed to load</p>
                          <button
                            onClick={() => window.open(href, '_blank')}
                            className="text-blue-500 hover:text-blue-600 text-xs mt-1 underline"
                          >
                            View original link
                          </button>
                        </div>
                      </div>
                    </div>
                  );
                }
                
                // Regular link rendering
                return (
                  <a
                    {...props}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={`inline-flex items-center gap-1 hover:underline transition-colors ${
                      message.sender === 'user' 
                        ? 'text-blue-200 hover:text-blue-100' 
                        : 'text-blue-600 hover:text-blue-500'
                    }`}
                  >
                    <LinkIcon className="w-3 h-3" />
                    {props.children}
                  </a>
                );
              },
              code: ({ node, className, children, ...props }) => {
                const isInline = !className || !className.includes('language-');
                return (
                  <code
                    {...props}
                    className={`${isInline ? 'px-1.5 py-0.5 rounded text-sm' : 'block p-3 rounded-lg overflow-x-auto text-sm'} ${
                      message.sender === 'user'
                        ? 'bg-blue-800 text-blue-100'
                        : 'bg-gray-100 text-gray-800'
                    }`}
                  >
                    {children}
                  </code>
                );
              },
              pre: ({ node, ...props }) => (
                <pre
                  {...props}
                  className={`p-0 m-0 rounded-lg overflow-hidden ${
                    message.sender === 'user'
                      ? 'bg-blue-800'
                      : 'bg-gray-100'
                  }`}
                />
              )
            }}
          >
            {message.content}
          </ReactMarkdown>
        </div>
      </div>
    );
  };

  const formatMessageTime = (timestamp: Date): string => {
    return timestamp.toLocaleTimeString('en-US', { 
      hour: 'numeric', 
      minute: '2-digit',
      hour12: true 
    });
  };

  if (isLoading || !agent) {
    return (
      <div className="flex items-center justify-center h-full bg-gradient-to-br from-gray-50 to-gray-100">
        <div className="text-center">
          <LoadingSpinner size="lg" />
          <p className="mt-4 text-gray-600">Loading conversation...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      {/* Header - Fixed height to prevent layout shifts */}
      <div className="flex-shrink-0 bg-white border-b border-gray-200 px-4 py-3 shadow-sm">
        <div className="flex items-center justify-between max-w-4xl mx-auto">
          <div className="flex items-center space-x-4">
            <button
              onClick={() => navigate('/agents')}
              className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-full transition-colors"
            >
              <ArrowLeftIcon className="w-5 h-5" />
            </button>
            
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full flex items-center justify-center shadow-md">
                <span className="text-white font-semibold text-lg">
                  {agent.name.charAt(0).toUpperCase()}
                </span>
              </div>
              <div>
                <h1 className="text-lg font-semibold text-gray-900">{agent.name}</h1>
                <p className="text-sm text-gray-500 flex items-center">
                  <span className="w-2 h-2 bg-green-400 rounded-full mr-2"></span>
                  Active • {agent.tools.length} tools connected
                </p>
              </div>
            </div>
          </div>
          
          <button
            onClick={() => {
              setMessages([]);
              setHistoryOffset(0);
              setHasMoreHistory(true);
              loadChatHistory(0, true);
              toast.success('Chat cleared');
            }}
            className="px-3 py-2 text-sm text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors"
          >
            Clear Chat
          </button>
        </div>
      </div>

      {/* Messages Container - Flex grow to fill available space */}
      <div 
        ref={messagesContainerRef}
        className="flex-1 overflow-y-auto px-4 py-6 min-h-0"
        style={{ scrollBehavior: 'auto' }}
      >
        <div className="max-w-4xl mx-auto space-y-6">
          {isLoadingHistory && (
            <div className="flex justify-center py-4">
              <div className="flex items-center space-x-2 text-gray-500">
                <LoadingSpinner size="sm" />
                <span className="text-sm">Loading more messages...</span>
              </div>
            </div>
          )}

          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-2xl rounded-2xl px-4 py-3 shadow-sm ${
                  message.sender === 'user'
                    ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white'
                    : 'bg-white text-gray-800 border border-gray-200'
                }`}
              >
                {renderMessageContent(message)}
                <div className={`text-xs mt-2 ${
                  message.sender === 'user' ? 'text-blue-100' : 'text-gray-400'
                }`}>
                  {formatMessageTime(message.timestamp)}
                </div>
              </div>
            </div>
          ))}
          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Scroll to Bottom Button */}
      {showScrollToBottom && (
        <div className="fixed bottom-32 right-6 z-10">
          <button
            onClick={() => {
              setIsUserScrolling(false);
              scrollToBottom(true);
            }}
            className="p-3 bg-blue-600 text-white rounded-full shadow-lg hover:bg-blue-700 transition-colors"
          >
            <ArrowDownIcon className="w-5 h-5" />
          </button>
        </div>
      )}

      {/* Input Area - Fixed height to prevent layout shifts */}
      <div className="flex-shrink-0 bg-white border-t border-gray-200 px-4 py-4 shadow-lg">
        <div className="max-w-4xl mx-auto">
          {/* Image Previews */}
          {imagePreviewUrls.length > 0 && (
            <div className="mb-4 flex space-x-2 overflow-x-auto pb-2">
              {imagePreviewUrls.map((url, index) => (
                <div key={index} className="relative flex-shrink-0">
                  <img
                    src={url}
                    alt={`Preview ${index + 1}`}
                    className="w-16 h-16 object-cover rounded-lg shadow-sm"
                  />
                  <button
                    onClick={() => removeImage(index)}
                    className="absolute -top-2 -right-2 w-5 h-5 bg-red-500 text-white rounded-full flex items-center justify-center text-xs hover:bg-red-600 transition-colors"
                  >
                    <XMarkIcon className="w-3 h-3" />
                  </button>
                </div>
              ))}
            </div>
          )}

          {/* Upload Status */}
          {isUploading && (
            <div className="mb-3 flex items-center space-x-2 text-blue-600 text-sm">
              <LoadingSpinner size="sm" />
              <span>Uploading images...</span>
            </div>
          )}

          {/* Input Row */}
          <div className="flex items-end space-x-3">
            <input
              ref={fileInputRef}
              type="file"
              multiple
              accept="image/*"
              onChange={handleImageSelect}
              className="hidden"
            />
            
            <button
              onClick={() => fileInputRef.current?.click()}
              className="p-3 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-full transition-colors flex-shrink-0"
              disabled={isSending}
            >
              <PhotoIcon className="w-5 h-5" />
            </button>

            <div className="flex-1">
              <textarea
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyDown={handleKeyPress}
                placeholder={`Message ${agent.name}... (Markdown supported)`}
                className="w-full px-4 py-3 border border-gray-300 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none bg-gray-50 placeholder-gray-500"
                rows={1}
                style={{ minHeight: '52px', maxHeight: '120px' }}
                disabled={isSending}
              />
            </div>

            <button
              onClick={sendMessage}
              disabled={(!inputMessage.trim() && selectedImages.length === 0) || isSending}
              className="p-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-full hover:from-blue-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 flex-shrink-0 shadow-md hover:shadow-lg"
            >
              {isSending ? (
                <LoadingSpinner size="sm" />
              ) : (
                <PaperAirplaneIcon className="w-5 h-5" />
              )}
            </button>
          </div>

          {/* Helper Text */}
          <div className="mt-2 text-xs text-gray-500 text-center">
            Press Enter to send • Shift+Enter for new line • Max 5 images
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatPage; 