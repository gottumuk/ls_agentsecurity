import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import ChatPanel from './ChatPanel';
import { ChatMessage } from '../types';
import { WebSocketService, createWebSocketService } from '../services/websocket';
import './chat.css';

export default function Chat() {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [wsService, setWsService] = useState<WebSocketService | null>(null);

  // Initialize WebSocket connection
  useEffect(() => {
    if (!user?.tokens.idToken) {
      return;
    }

    // TODO: Replace with actual WebSocket URL from environment
    const wsUrl = import.meta.env.VITE_WEBSOCKET_URL || 'wss://your-api-gateway-url';
    
    const service = createWebSocketService({
      url: wsUrl,
      token: user.tokens.idToken,
      reconnect: true,
    });

    // Handle connection state changes
    service.onStateChange((state) => {
      setIsConnected(state === 'connected');
    });

    // Handle incoming messages
    service.onMessage((message) => {
      if (message.type === 'response') {
        const chatMessage: ChatMessage = {
          id: crypto.randomUUID(),
          timestamp: Date.now(),
          sender: 'agent',
          content: message.payload.content || message.payload.response || 'No response',
          metadata: message.payload.metadata,
        };
        setMessages((prev) => [...prev, chatMessage]);
        setIsLoading(false);
      } else if (message.type === 'error') {
        const errorMessage: ChatMessage = {
          id: crypto.randomUUID(),
          timestamp: Date.now(),
          sender: 'agent',
          content: `Error: ${message.payload.error || 'Unknown error'}`,
        };
        setMessages((prev) => [...prev, errorMessage]);
        setIsLoading(false);
      }
    });

    // Handle errors
    service.onError((error) => {
      console.error('WebSocket error:', error);
      const errorMessage: ChatMessage = {
        id: crypto.randomUUID(),
        timestamp: Date.now(),
        sender: 'agent',
        content: `Connection error: ${error.message}`,
      };
      setMessages((prev) => [...prev, errorMessage]);
      setIsLoading(false);
    });

    // Connect to WebSocket
    service.connect();
    setWsService(service);

    // Cleanup on unmount
    return () => {
      service.disconnect();
    };
  }, [user?.tokens.idToken]);

  const handleSignOut = async () => {
    if (wsService) {
      wsService.disconnect();
    }
    await signOut();
    navigate('/signin');
  };

  const handleSendMessage = (content: string) => {
    if (!wsService || !isConnected) {
      return;
    }

    // Add user message to chat
    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      timestamp: Date.now(),
      sender: 'user',
      content,
    };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    // Send query to backend
    try {
      wsService.sendQuery(content, 'both');
    } catch (error) {
      console.error('Failed to send message:', error);
      setIsLoading(false);
    }
  };

  return (
    <div className="chat-container">
      <header className="chat-header">
        <h1>AI Agent Security Demo</h1>
        <div className="user-info">
          <span>Signed in as: {user?.email}</span>
          <button onClick={handleSignOut} className="btn-secondary">
            Sign Out
          </button>
        </div>
      </header>

      <div className="chat-content">
        <ChatPanel
          messages={messages}
          onSendMessage={handleSendMessage}
          isConnected={isConnected}
          isLoading={isLoading}
          title="AI Agent Chat"
        />
      </div>
    </div>
  );
}
