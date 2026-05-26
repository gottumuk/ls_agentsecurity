import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ChatPanel from './ChatPanel';
import { ChatMessage } from '../types';

describe('ChatPanel - Auto-Scroll and Input Behavior', () => {
  const mockOnSendMessage = vi.fn();
  
  const createMessage = (id: string, content: string): ChatMessage => ({
    id,
    timestamp: Date.now(),
    sender: 'user',
    content,
  });

  beforeEach(() => {
    mockOnSendMessage.mockClear();
  });

  describe('Requirement 6.4: Auto-scroll on new messages', () => {
    it('should auto-scroll to bottom when new messages arrive', async () => {
      const initialMessages = [
        createMessage('1', 'First message'),
        createMessage('2', 'Second message'),
      ];

      const { rerender } = render(
        <ChatPanel
          messages={initialMessages}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
        />
      );

      // Mock scrollIntoView
      const scrollIntoViewMock = vi.fn();
      Element.prototype.scrollIntoView = scrollIntoViewMock;

      // Add a new message
      const updatedMessages = [
        ...initialMessages,
        createMessage('3', 'Third message'),
      ];

      rerender(
        <ChatPanel
          messages={updatedMessages}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
        />
      );

      // Wait for useEffect to trigger
      await waitFor(() => {
        expect(scrollIntoViewMock).toHaveBeenCalledWith({ behavior: 'smooth' });
      });
    });

    it('should trigger auto-scroll for each new message added', async () => {
      const scrollIntoViewMock = vi.fn();
      Element.prototype.scrollIntoView = scrollIntoViewMock;

      const { rerender } = render(
        <ChatPanel
          messages={[createMessage('1', 'Message 1')]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
        />
      );

      await waitFor(() => {
        expect(scrollIntoViewMock).toHaveBeenCalled();
      });

      const callCount1 = scrollIntoViewMock.mock.calls.length;

      // Add second message
      rerender(
        <ChatPanel
          messages={[
            createMessage('1', 'Message 1'),
            createMessage('2', 'Message 2'),
          ]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
        />
      );

      await waitFor(() => {
        expect(scrollIntoViewMock.mock.calls.length).toBeGreaterThan(callCount1);
      });
    });
  });

  describe('Requirement 8.5: Input placeholder based on connection state', () => {
    it('should show "Connecting..." when disconnected', () => {
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={false}
        />
      );

      const input = screen.getByTestId('message-input');
      expect(input).toHaveAttribute('placeholder', 'Connecting...');
    });

    it('should show "Waiting for response..." when loading', () => {
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
          isLoading={true}
        />
      );

      const input = screen.getByTestId('message-input');
      expect(input).toHaveAttribute('placeholder', 'Waiting for response...');
    });

    it('should show "Type your query..." when connected and not loading', () => {
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
          isLoading={false}
        />
      );

      const input = screen.getByTestId('message-input');
      expect(input).toHaveAttribute('placeholder', 'Type your query...');
    });

    it('should update placeholder when connection state changes', () => {
      const { rerender } = render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={false}
        />
      );

      let input = screen.getByTestId('message-input');
      expect(input).toHaveAttribute('placeholder', 'Connecting...');

      // Connection established
      rerender(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
        />
      );

      input = screen.getByTestId('message-input');
      expect(input).toHaveAttribute('placeholder', 'Type your query...');
    });

    it('should update placeholder when loading state changes', () => {
      const { rerender } = render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
          isLoading={false}
        />
      );

      let input = screen.getByTestId('message-input');
      expect(input).toHaveAttribute('placeholder', 'Type your query...');

      // Start loading
      rerender(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
          isLoading={true}
        />
      );

      input = screen.getByTestId('message-input');
      expect(input).toHaveAttribute('placeholder', 'Waiting for response...');
    });
  });

  describe('Requirement 8.4: Input disabled when disconnected', () => {
    it('should disable input when disconnected', () => {
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={false}
        />
      );

      const input = screen.getByTestId('message-input');
      expect(input).toBeDisabled();
    });

    it('should enable input when connected', () => {
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
        />
      );

      const input = screen.getByTestId('message-input');
      expect(input).not.toBeDisabled();
    });

    it('should not allow typing when disconnected', async () => {
      const user = userEvent.setup();
      
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={false}
        />
      );

      const input = screen.getByTestId('message-input') as HTMLTextAreaElement;
      
      // Try to type
      await user.click(input);
      await user.keyboard('test message');

      // Input should remain empty because it's disabled
      expect(input.value).toBe('');
    });

    it('should allow typing when connected', async () => {
      const user = userEvent.setup();
      
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
        />
      );

      const input = screen.getByTestId('message-input') as HTMLTextAreaElement;
      
      await user.click(input);
      await user.keyboard('test message');

      expect(input.value).toBe('test message');
    });
  });

  describe('Requirement 8.6: Send button disabled when disconnected or loading', () => {
    it('should disable send button when disconnected', () => {
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={false}
        />
      );

      const sendButton = screen.getByTestId('send-button');
      expect(sendButton).toBeDisabled();
    });

    it('should disable send button when loading', () => {
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
          isLoading={true}
        />
      );

      const sendButton = screen.getByTestId('send-button');
      expect(sendButton).toBeDisabled();
    });

    it('should enable send button when connected and not loading (with text)', async () => {
      const user = userEvent.setup();
      
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
          isLoading={false}
        />
      );

      const input = screen.getByTestId('message-input');
      await user.click(input);
      await user.keyboard('test message');

      const sendButton = screen.getByTestId('send-button');
      expect(sendButton).not.toBeDisabled();
    });

    it('should disable send button when input is empty even if connected', () => {
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
          isLoading={false}
        />
      );

      const sendButton = screen.getByTestId('send-button');
      expect(sendButton).toBeDisabled();
    });

    it('should not call onSendMessage when button is disabled', async () => {
      const user = userEvent.setup();
      
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={false}
        />
      );

      const sendButton = screen.getByTestId('send-button');
      await user.click(sendButton);

      expect(mockOnSendMessage).not.toHaveBeenCalled();
    });

    it('should call onSendMessage when button is enabled and clicked', async () => {
      const user = userEvent.setup();
      
      render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
          isLoading={false}
        />
      );

      const input = screen.getByTestId('message-input');
      await user.click(input);
      await user.keyboard('test message');

      const sendButton = screen.getByTestId('send-button');
      await user.click(sendButton);

      expect(mockOnSendMessage).toHaveBeenCalledWith('test message');
    });
  });

  describe('Combined behavior scenarios', () => {
    it('should handle connection state transitions correctly', async () => {
      const user = userEvent.setup();
      
      const { rerender } = render(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={false}
        />
      );

      // Initially disconnected
      let input = screen.getByTestId('message-input');
      let sendButton = screen.getByTestId('send-button');
      expect(input).toBeDisabled();
      expect(sendButton).toBeDisabled();
      expect(input).toHaveAttribute('placeholder', 'Connecting...');

      // Connect
      rerender(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
        />
      );

      input = screen.getByTestId('message-input');
      sendButton = screen.getByTestId('send-button');
      expect(input).not.toBeDisabled();
      expect(input).toHaveAttribute('placeholder', 'Type your query...');

      // Type message
      await user.click(input);
      await user.keyboard('test');
      expect(sendButton).not.toBeDisabled();

      // Start loading
      rerender(
        <ChatPanel
          messages={[]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
          isLoading={true}
        />
      );

      input = screen.getByTestId('message-input');
      sendButton = screen.getByTestId('send-button');
      expect(input).toBeDisabled();
      expect(sendButton).toBeDisabled();
      expect(input).toHaveAttribute('placeholder', 'Waiting for response...');
    });

    it('should auto-scroll even when loading', async () => {
      const scrollIntoViewMock = vi.fn();
      Element.prototype.scrollIntoView = scrollIntoViewMock;

      const { rerender } = render(
        <ChatPanel
          messages={[createMessage('1', 'Message 1')]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
          isLoading={true}
        />
      );

      await waitFor(() => {
        expect(scrollIntoViewMock).toHaveBeenCalled();
      });

      const callCount = scrollIntoViewMock.mock.calls.length;

      // Add message while loading
      rerender(
        <ChatPanel
          messages={[
            createMessage('1', 'Message 1'),
            createMessage('2', 'Message 2'),
          ]}
          onSendMessage={mockOnSendMessage}
          isConnected={true}
          isLoading={true}
        />
      );

      await waitFor(() => {
        expect(scrollIntoViewMock.mock.calls.length).toBeGreaterThan(callCount);
      });
    });
  });
});
