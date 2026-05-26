import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import ChatPanel from './ChatPanel';
import { ChatMessage } from '../types';

describe('ChatPanel', () => {
  const mockMessages: ChatMessage[] = [
    {
      id: '1',
      timestamp: Date.now(),
      sender: 'user',
      content: 'Hello',
    },
    {
      id: '2',
      timestamp: Date.now(),
      sender: 'agent',
      content: 'Hi there!',
    },
  ];

  it('renders chat panel with title', () => {
    const onSendMessage = vi.fn();
    render(
      <ChatPanel
        messages={[]}
        onSendMessage={onSendMessage}
        isConnected={true}
        title="Test Chat"
      />
    );
    
    expect(screen.getByText('Test Chat')).toBeInTheDocument();
  });

  it('displays connection status', () => {
    const onSendMessage = vi.fn();
    render(
      <ChatPanel
        messages={[]}
        onSendMessage={onSendMessage}
        isConnected={true}
      />
    );
    
    expect(screen.getByText('Connected')).toBeInTheDocument();
    const statusIndicator = screen.getByTestId('connection-status');
    expect(statusIndicator).toHaveClass('connected');
  });

  it('displays disconnected status', () => {
    const onSendMessage = vi.fn();
    render(
      <ChatPanel
        messages={[]}
        onSendMessage={onSendMessage}
        isConnected={false}
      />
    );
    
    expect(screen.getByText('Disconnected')).toBeInTheDocument();
    const statusIndicator = screen.getByTestId('connection-status');
    expect(statusIndicator).toHaveClass('disconnected');
  });

  it('renders messages', () => {
    const onSendMessage = vi.fn();
    render(
      <ChatPanel
        messages={mockMessages}
        onSendMessage={onSendMessage}
        isConnected={true}
      />
    );
    
    expect(screen.getByText('Hello')).toBeInTheDocument();
    expect(screen.getByText('Hi there!')).toBeInTheDocument();
  });

  it('displays empty state when no messages', () => {
    const onSendMessage = vi.fn();
    render(
      <ChatPanel
        messages={[]}
        onSendMessage={onSendMessage}
        isConnected={true}
      />
    );
    
    expect(screen.getByText('No messages yet. Start a conversation!')).toBeInTheDocument();
  });

  it('displays loading indicator when loading', () => {
    const onSendMessage = vi.fn();
    render(
      <ChatPanel
        messages={mockMessages}
        onSendMessage={onSendMessage}
        isConnected={true}
        isLoading={true}
      />
    );
    
    expect(screen.getByTestId('loading-indicator')).toBeInTheDocument();
  });

  it('calls onSendMessage when message is sent', () => {
    const onSendMessage = vi.fn();
    render(
      <ChatPanel
        messages={[]}
        onSendMessage={onSendMessage}
        isConnected={true}
      />
    );
    
    const input = screen.getByTestId('message-input');
    const button = screen.getByTestId('send-button');
    
    fireEvent.change(input, { target: { value: 'New message' } });
    fireEvent.click(button);
    
    expect(onSendMessage).toHaveBeenCalledWith('New message');
  });

  it('disables input when not connected', () => {
    const onSendMessage = vi.fn();
    render(
      <ChatPanel
        messages={[]}
        onSendMessage={onSendMessage}
        isConnected={false}
      />
    );
    
    const input = screen.getByTestId('message-input');
    expect(input).toBeDisabled();
  });

  it('disables input when loading', () => {
    const onSendMessage = vi.fn();
    render(
      <ChatPanel
        messages={[]}
        onSendMessage={onSendMessage}
        isConnected={true}
        isLoading={true}
      />
    );
    
    const input = screen.getByTestId('message-input');
    expect(input).toBeDisabled();
  });
});
