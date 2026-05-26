import { useEffect, useRef } from 'react';
import Message from './Message';
import MessageInput from './MessageInput';
import { ChatMessage } from '../types';

interface ChatPanelProps {
  messages: ChatMessage[];
  onSendMessage: (message: string) => void;
  isConnected: boolean;
  isLoading?: boolean;
  title?: string;
  hideHeader?: boolean;
}

export default function ChatPanel({ 
  messages, 
  onSendMessage, 
  isConnected,
  isLoading = false,
  title = 'Chat',
  hideHeader = false
}: ChatPanelProps) {
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messagesContainerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages]);

  return (
    <div className="chat-panel" data-testid="chat-panel">
      {!hideHeader && (
        <div className="chat-panel-header">
          <h2 className="chat-panel-title">{title}</h2>
          <div className="connection-status">
            <span 
              className={`status-indicator ${isConnected ? 'connected' : 'disconnected'}`}
              data-testid="connection-status"
            />
            <span className="status-text">
              {isConnected ? 'Connected' : 'Disconnected'}
            </span>
          </div>
        </div>
      )}

      <div 
        className="messages-container" 
        ref={messagesContainerRef}
        data-testid="messages-container"
      >
        {messages.length === 0 ? (
          <div className="empty-state">
            <p>No messages yet. Start a conversation!</p>
          </div>
        ) : (
          <>
            {messages.map((message) => (
              <Message key={message.id} message={message} />
            ))}
            {isLoading && (
              <div className="loading-indicator" data-testid="loading-indicator">
                <span className="loading-dot"></span>
                <span className="loading-dot"></span>
                <span className="loading-dot"></span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      <div className="chat-panel-footer">
        <MessageInput 
          onSendMessage={onSendMessage}
          disabled={!isConnected || isLoading}
          placeholder={
            !isConnected 
              ? 'Connecting...' 
              : isLoading 
                ? 'Waiting for response...'
                : 'Type your query...'
          }
        />
      </div>
    </div>
  );
}
