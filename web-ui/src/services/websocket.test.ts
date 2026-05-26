import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { WebSocketService, ConnectionState, WebSocketMessage } from './websocket';

// Mock WebSocket
class MockWebSocket {
  public onopen: ((event: Event) => void) | null = null;
  public onmessage: ((event: MessageEvent) => void) | null = null;
  public onerror: ((event: Event) => void) | null = null;
  public onclose: ((event: CloseEvent) => void) | null = null;
  public readyState: number = WebSocket.CONNECTING;
  public url: string;

  constructor(url: string) {
    this.url = url;
  }

  send(_data: string): void {
    // Mock send
  }

  close(code?: number, reason?: string): void {
    this.readyState = WebSocket.CLOSED;
    if (this.onclose) {
      this.onclose(new CloseEvent('close', { code: code || 1000, reason: reason || '' }));
    }
  }

  // Helper methods for testing
  simulateOpen(): void {
    this.readyState = WebSocket.OPEN;
    if (this.onopen) {
      this.onopen(new Event('open'));
    }
  }

  simulateMessage(data: any): void {
    if (this.onmessage) {
      this.onmessage(new MessageEvent('message', { data: JSON.stringify(data) }));
    }
  }

  simulateError(): void {
    if (this.onerror) {
      this.onerror(new Event('error'));
    }
  }

  simulateClose(code: number = 1000, reason: string = ''): void {
    this.readyState = WebSocket.CLOSED;
    if (this.onclose) {
      this.onclose(new CloseEvent('close', { code, reason }));
    }
  }
}

describe('WebSocketService', () => {
  let mockWebSocket: MockWebSocket;
  let service: WebSocketService;

  beforeEach(() => {
    // Mock global WebSocket - must use function syntax for constructor
    vi.stubGlobal('WebSocket', vi.fn(function(this: any, url: string) {
      mockWebSocket = new MockWebSocket(url);
      return mockWebSocket;
    }));

    // Mock timers
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.restoreAllMocks();
    vi.useRealTimers();
  });

  describe('Connection Management', () => {
    it('should connect with JWT token in query parameter', () => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'test-jwt-token',
      });

      service.connect();

      expect(mockWebSocket.url).toBe('wss://example.com/ws?token=test-jwt-token');
    });

    it('should transition to connected state on successful connection', () => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'test-token',
      });

      const stateChanges: ConnectionState[] = [];
      service.onStateChange((state) => stateChanges.push(state));

      service.connect();
      expect(service.getState()).toBe('connecting');

      mockWebSocket.simulateOpen();
      expect(service.getState()).toBe('connected');
      expect(stateChanges).toEqual(['connecting', 'connected']);
    });

    it('should not connect if already connected', () => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'test-token',
      });

      service.connect();
      mockWebSocket.simulateOpen();

      const consoleSpy = vi.spyOn(console, 'warn').mockImplementation(() => {});
      service.connect();

      expect(consoleSpy).toHaveBeenCalledWith('WebSocket already connected or connecting');
      consoleSpy.mockRestore();
    });

    it('should disconnect cleanly', () => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'test-token',
      });

      service.connect();
      mockWebSocket.simulateOpen();

      service.disconnect();

      expect(service.getState()).toBe('disconnected');
      expect(service.isConnected()).toBe(false);
    });
  });

  describe('Message Handling', () => {
    beforeEach(() => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'test-token',
      });
      service.connect();
      mockWebSocket.simulateOpen();
    });

    it('should send messages when connected', () => {
      const sendSpy = vi.spyOn(mockWebSocket, 'send');

      const message: WebSocketMessage = {
        type: 'query',
        payload: { query: 'test query' },
      };

      service.send(message);

      expect(sendSpy).toHaveBeenCalledWith(JSON.stringify(message));
    });

    it('should throw error when sending while disconnected', () => {
      service.disconnect();

      expect(() => {
        service.send({ type: 'query', payload: {} });
      }).toThrow('WebSocket is not connected');
    });

    it('should receive and parse messages', () => {
      const messages: WebSocketMessage[] = [];
      service.onMessage((msg) => messages.push(msg));

      const testMessage: WebSocketMessage = {
        type: 'response',
        payload: { content: 'test response' },
      };

      mockWebSocket.simulateMessage(testMessage);

      expect(messages).toHaveLength(1);
      expect(messages[0]).toEqual(testMessage);
    });

    it('should handle multiple message handlers', () => {
      const handler1Messages: WebSocketMessage[] = [];
      const handler2Messages: WebSocketMessage[] = [];

      service.onMessage((msg) => handler1Messages.push(msg));
      service.onMessage((msg) => handler2Messages.push(msg));

      const testMessage: WebSocketMessage = {
        type: 'response',
        payload: { content: 'test' },
      };

      mockWebSocket.simulateMessage(testMessage);

      expect(handler1Messages).toHaveLength(1);
      expect(handler2Messages).toHaveLength(1);
    });

    it('should allow unregistering message handlers', () => {
      const messages: WebSocketMessage[] = [];
      const unregister = service.onMessage((msg) => messages.push(msg));

      mockWebSocket.simulateMessage({ type: 'response', payload: {} });
      expect(messages).toHaveLength(1);

      unregister();

      mockWebSocket.simulateMessage({ type: 'response', payload: {} });
      expect(messages).toHaveLength(1); // Should not increase
    });

    it('should send query with implementation type', () => {
      const sendSpy = vi.spyOn(mockWebSocket, 'send');

      service.sendQuery('test query', 'secured');

      expect(sendSpy).toHaveBeenCalledWith(
        JSON.stringify({
          type: 'query',
          payload: {
            query: 'test query',
            implementation: 'secured',
          },
        })
      );
    });
  });

  describe('Reconnection Logic', () => {
    beforeEach(() => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'test-token',
        reconnect: true,
      });
    });

    it('should reconnect with exponential backoff: 1s, 2s, 4s, 8s, 16s', () => {
      service.connect();
      mockWebSocket.simulateOpen();

      // First disconnect
      mockWebSocket.simulateClose(1006, 'Connection lost');
      expect(service.getState()).toBe('disconnected');

      // Should schedule reconnect at 1s
      vi.advanceTimersByTime(1000);
      expect(service.getState()).toBe('connecting');
      mockWebSocket.simulateClose(1006, 'Connection lost');

      // Should schedule reconnect at 2s
      vi.advanceTimersByTime(2000);
      expect(service.getState()).toBe('connecting');
      mockWebSocket.simulateClose(1006, 'Connection lost');

      // Should schedule reconnect at 4s
      vi.advanceTimersByTime(4000);
      expect(service.getState()).toBe('connecting');
      mockWebSocket.simulateClose(1006, 'Connection lost');

      // Should schedule reconnect at 8s
      vi.advanceTimersByTime(8000);
      expect(service.getState()).toBe('connecting');
      mockWebSocket.simulateClose(1006, 'Connection lost');

      // Should schedule reconnect at 16s
      vi.advanceTimersByTime(16000);
      expect(service.getState()).toBe('connecting');
    });

    it('should cap reconnection delay at 30 seconds', () => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'test-token',
        reconnect: true,
        maxReconnectDelay: 30000,
      });

      service.connect();
      mockWebSocket.simulateOpen();

      // Simulate many disconnections to exceed the exponential backoff array
      for (let i = 0; i < 10; i++) {
        mockWebSocket.simulateClose(1006, 'Connection lost');
        const delay = i < 5 ? [1000, 2000, 4000, 8000, 16000][i] : 30000;
        vi.advanceTimersByTime(delay);
      }

      // After many attempts, should still be capped at 30s
      expect(service.getState()).toBe('connecting');
    });

    it('should not reconnect when explicitly disconnected', () => {
      service.connect();
      mockWebSocket.simulateOpen();

      service.disconnect();

      vi.advanceTimersByTime(10000);
      expect(service.getState()).toBe('disconnected');
    });

    it('should not reconnect when reconnect is disabled', () => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'test-token',
        reconnect: false,
      });

      service.connect();
      mockWebSocket.simulateOpen();
      mockWebSocket.simulateClose(1006, 'Connection lost');

      vi.advanceTimersByTime(10000);
      expect(service.getState()).toBe('disconnected');
    });

    it('should reset reconnect attempts on successful connection', () => {
      service.connect();
      mockWebSocket.simulateOpen();

      // First disconnect and reconnect
      mockWebSocket.simulateClose(1006, 'Connection lost');
      vi.advanceTimersByTime(1000);
      mockWebSocket.simulateOpen();

      // Second disconnect should start from 1s again
      mockWebSocket.simulateClose(1006, 'Connection lost');
      vi.advanceTimersByTime(999);
      expect(service.getState()).toBe('disconnected');
      vi.advanceTimersByTime(1);
      expect(service.getState()).toBe('connecting');
    });
  });

  describe('Heartbeat Mechanism', () => {
    beforeEach(() => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'test-token',
        heartbeatInterval: 30000,
      });
      service.connect();
      mockWebSocket.simulateOpen();
    });

    it('should send ping every 30 seconds', () => {
      const sendSpy = vi.spyOn(mockWebSocket, 'send');

      // Advance time by 30 seconds
      vi.advanceTimersByTime(30000);

      expect(sendSpy).toHaveBeenCalledWith(
        JSON.stringify({ type: 'ping', payload: {} })
      );

      // Simulate pong response to prevent timeout
      mockWebSocket.simulateMessage({ type: 'pong', payload: {} });

      // Advance another 30 seconds
      vi.advanceTimersByTime(30000);

      expect(sendSpy).toHaveBeenCalledTimes(2);
    });

    it('should handle pong responses', () => {
      const messages: WebSocketMessage[] = [];
      service.onMessage((msg) => messages.push(msg));

      mockWebSocket.simulateMessage({ type: 'pong', payload: {} });

      // Pong should not be passed to message handlers
      expect(messages).toHaveLength(0);
    });

    it('should close connection if no pong received', () => {
      const closeSpy = vi.spyOn(mockWebSocket, 'close');

      // Send ping
      vi.advanceTimersByTime(30000);

      // Wait for pong timeout (10s) + heartbeat interval (30s)
      vi.advanceTimersByTime(40000);

      expect(closeSpy).toHaveBeenCalledWith(1000, 'Heartbeat timeout');
    });

    it('should not timeout if pong is received', () => {
      const closeSpy = vi.spyOn(mockWebSocket, 'close');

      // Send ping and receive pong
      vi.advanceTimersByTime(30000);
      mockWebSocket.simulateMessage({ type: 'pong', payload: {} });

      // Wait for next heartbeat
      vi.advanceTimersByTime(30000);

      expect(closeSpy).not.toHaveBeenCalled();
    });

    it('should stop heartbeat on disconnect', () => {
      const sendSpy = vi.spyOn(mockWebSocket, 'send');

      service.disconnect();

      vi.advanceTimersByTime(30000);

      expect(sendSpy).not.toHaveBeenCalled();
    });
  });

  describe('Error Handling', () => {
    beforeEach(() => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'test-token',
      });
    });

    it('should transition to error state on connection error', () => {
      service.connect();
      mockWebSocket.simulateError();

      expect(service.getState()).toBe('error');
    });

    it('should notify error handlers', () => {
      const errors: Error[] = [];
      service.onError((err) => errors.push(err));

      service.connect();
      mockWebSocket.simulateError();

      expect(errors).toHaveLength(1);
      expect(errors[0].message).toBe('WebSocket connection error');
    });

    it('should handle malformed messages gracefully', () => {
      const errors: Error[] = [];
      service.onError((err) => errors.push(err));

      service.connect();
      mockWebSocket.simulateOpen();

      // Simulate malformed JSON
      if (mockWebSocket.onmessage) {
        mockWebSocket.onmessage(new MessageEvent('message', { data: 'invalid json' }));
      }

      expect(errors).toHaveLength(1);
      expect(errors[0].message).toBe('Failed to parse message');
    });
  });

  describe('Token Management', () => {
    it('should update token and reconnect if connected', () => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'old-token',
      });

      service.connect();
      mockWebSocket.simulateOpen();

      const oldUrl = mockWebSocket.url;

      service.updateToken('new-token');

      // Should have disconnected and reconnected with new token
      expect(mockWebSocket.url).toContain('new-token');
      expect(mockWebSocket.url).not.toBe(oldUrl);
    });

    it('should update token without reconnecting if disconnected', () => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'old-token',
      });

      service.updateToken('new-token');

      // Should not have created a connection
      expect(service.getState()).toBe('disconnected');
    });
  });

  describe('State Management', () => {
    beforeEach(() => {
      service = new WebSocketService({
        url: 'wss://example.com/ws',
        token: 'test-token',
      });
    });

    it('should track connection state correctly', () => {
      expect(service.getState()).toBe('disconnected');
      expect(service.isConnected()).toBe(false);

      service.connect();
      expect(service.getState()).toBe('connecting');
      expect(service.isConnected()).toBe(false);

      mockWebSocket.simulateOpen();
      expect(service.getState()).toBe('connected');
      expect(service.isConnected()).toBe(true);

      service.disconnect();
      expect(service.getState()).toBe('disconnected');
      expect(service.isConnected()).toBe(false);
    });

    it('should notify state change handlers', () => {
      const states: ConnectionState[] = [];
      service.onStateChange((state) => states.push(state));

      service.connect();
      mockWebSocket.simulateOpen();
      service.disconnect();

      expect(states).toEqual(['connecting', 'connected', 'disconnected']);
    });

    it('should not notify if state does not change', () => {
      const states: ConnectionState[] = [];
      service.onStateChange((state) => states.push(state));

      service.connect();
      mockWebSocket.simulateOpen();

      // Try to connect again (should be ignored)
      service.connect();

      expect(states).toEqual(['connecting', 'connected']);
    });
  });
});
