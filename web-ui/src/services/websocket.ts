/**
 * WebSocket Service for real-time communication with AI Agent backend
 * 
 * Features:
 * - Connection establishment with JWT token authentication
 * - Message sending and receiving
 * - Exponential backoff reconnection (1s, 2s, 4s, 8s, 16s, max 30s)
 * - Heartbeat ping/pong every 30 seconds
 * - Connection state management
 * - Event listeners for messages, errors, and connection state changes
 */

export type ConnectionState = 'disconnected' | 'connecting' | 'connected' | 'error';

export interface WebSocketMessage {
  type: 'query' | 'response' | 'error' | 'ping' | 'pong' | 'log' | 'metric';
  payload: any;
}

export interface WebSocketConfig {
  url: string;
  token: string;
  reconnect?: boolean;
  maxReconnectDelay?: number;
  heartbeatInterval?: number;
}

type MessageHandler = (message: WebSocketMessage) => void;
type StateChangeHandler = (state: ConnectionState) => void;
type ErrorHandler = (error: Error) => void;

export class WebSocketService {
  private ws: WebSocket | null = null;
  private config: Required<WebSocketConfig>;
  private state: ConnectionState = 'disconnected';
  private reconnectAttempts = 0;
  private reconnectTimeoutId: number | null = null;
  private heartbeatIntervalId: number | null = null;
  private messageHandlers: Set<MessageHandler> = new Set();
  private stateChangeHandlers: Set<StateChangeHandler> = new Set();
  private errorHandlers: Set<ErrorHandler> = new Set();
  private lastPongTime: number = Date.now();
  private shouldReconnect = true;

  // Exponential backoff delays: 1s, 2s, 4s, 8s, 16s, then capped at 30s
  private readonly RECONNECT_DELAYS = [1000, 2000, 4000, 8000, 16000];
  private readonly MAX_RECONNECT_DELAY = 30000;
  private readonly HEARTBEAT_INTERVAL = 30000; // 30 seconds
  private readonly PONG_TIMEOUT = 10000; // 10 seconds to receive pong

  constructor(config: WebSocketConfig) {
    this.config = {
      url: config.url,
      token: config.token,
      reconnect: config.reconnect ?? true,
      maxReconnectDelay: config.maxReconnectDelay ?? this.MAX_RECONNECT_DELAY,
      heartbeatInterval: config.heartbeatInterval ?? this.HEARTBEAT_INTERVAL,
    };
  }

  /**
   * Connect to WebSocket server with JWT token
   */
  public connect(): void {
    if (this.ws && (this.state === 'connected' || this.state === 'connecting')) {
      console.warn('WebSocket already connected or connecting');
      return;
    }

    this.shouldReconnect = true;
    this.setState('connecting');

    try {
      // Append JWT token as query parameter
      const url = `${this.config.url}?token=${encodeURIComponent(this.config.token)}`;
      this.ws = new WebSocket(url);

      this.ws.onopen = this.handleOpen.bind(this);
      this.ws.onmessage = this.handleMessage.bind(this);
      this.ws.onerror = this.handleError.bind(this);
      this.ws.onclose = this.handleClose.bind(this);
    } catch (error) {
      this.handleError(error as Event);
    }
  }

  /**
   * Disconnect from WebSocket server
   */
  public disconnect(): void {
    this.shouldReconnect = false;
    this.clearReconnectTimeout();
    this.clearHeartbeat();

    if (this.ws) {
      this.ws.close(1000, 'Client disconnect');
      this.ws = null;
    }

    this.setState('disconnected');
  }

  /**
   * Send a message through WebSocket
   */
  public send(message: WebSocketMessage): void {
    if (!this.ws || this.state !== 'connected') {
      throw new Error('WebSocket is not connected');
    }

    try {
      this.ws.send(JSON.stringify(message));
    } catch (error) {
      console.error('Failed to send message:', error);
      this.notifyError(new Error('Failed to send message'));
    }
  }

  /**
   * Send a query to the AI agent
   */
  public sendQuery(query: string, implementation: 'vulnerable' | 'secured' | 'both' = 'both'): void {
    this.send({
      type: 'query',
      payload: {
        query,
        implementation,
      },
    });
  }

  /**
   * Get current connection state
   */
  public getState(): ConnectionState {
    return this.state;
  }

  /**
   * Check if WebSocket is connected
   */
  public isConnected(): boolean {
    return this.state === 'connected';
  }

  /**
   * Register a message handler
   */
  public onMessage(handler: MessageHandler): () => void {
    this.messageHandlers.add(handler);
    return () => this.messageHandlers.delete(handler);
  }

  /**
   * Register a state change handler
   */
  public onStateChange(handler: StateChangeHandler): () => void {
    this.stateChangeHandlers.add(handler);
    return () => this.stateChangeHandlers.delete(handler);
  }

  /**
   * Register an error handler
   */
  public onError(handler: ErrorHandler): () => void {
    this.errorHandlers.add(handler);
    return () => this.errorHandlers.delete(handler);
  }

  /**
   * Update JWT token (useful for token refresh)
   */
  public updateToken(token: string): void {
    this.config.token = token;
    
    // Reconnect with new token if currently connected
    if (this.state === 'connected') {
      this.disconnect();
      this.connect();
    }
  }

  // Private methods

  private handleOpen(): void {
    console.log('WebSocket connected');
    this.setState('connected');
    this.reconnectAttempts = 0;
    this.lastPongTime = Date.now();
    this.startHeartbeat();
  }

  private handleMessage(event: MessageEvent): void {
    try {
      const message: WebSocketMessage = JSON.parse(event.data);

      // Handle pong response
      if (message.type === 'pong') {
        this.lastPongTime = Date.now();
        return;
      }

      // Notify all message handlers
      this.messageHandlers.forEach(handler => {
        try {
          handler(message);
        } catch (error) {
          console.error('Error in message handler:', error);
        }
      });
    } catch (error) {
      console.error('Failed to parse WebSocket message:', error);
      this.notifyError(new Error('Failed to parse message'));
    }
  }

  private handleError(event: Event): void {
    console.error('WebSocket error:', event);
    this.setState('error');
    this.notifyError(new Error('WebSocket connection error'));
  }

  private handleClose(event: CloseEvent): void {
    console.log(`WebSocket closed: code=${event.code}, reason=${event.reason}`);
    this.clearHeartbeat();
    this.ws = null;

    if (this.shouldReconnect && this.config.reconnect) {
      this.setState('disconnected');
      this.scheduleReconnect();
    } else {
      this.setState('disconnected');
    }
  }

  private scheduleReconnect(): void {
    this.clearReconnectTimeout();

    // Calculate delay with exponential backoff
    const delayIndex = Math.min(this.reconnectAttempts, this.RECONNECT_DELAYS.length - 1);
    const baseDelay = this.RECONNECT_DELAYS[delayIndex];
    const delay = Math.min(baseDelay, this.config.maxReconnectDelay);

    console.log(`Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts + 1})`);

    this.reconnectTimeoutId = window.setTimeout(() => {
      this.reconnectAttempts++;
      this.connect();
    }, delay);
  }

  private clearReconnectTimeout(): void {
    if (this.reconnectTimeoutId !== null) {
      clearTimeout(this.reconnectTimeoutId);
      this.reconnectTimeoutId = null;
    }
  }

  private startHeartbeat(): void {
    this.clearHeartbeat();

    this.heartbeatIntervalId = window.setInterval(() => {
      if (!this.ws || this.state !== 'connected') {
        this.clearHeartbeat();
        return;
      }

      // Check if we received pong recently
      const timeSinceLastPong = Date.now() - this.lastPongTime;
      if (timeSinceLastPong > this.PONG_TIMEOUT + this.config.heartbeatInterval) {
        console.warn('Heartbeat timeout - no pong received');
        this.ws.close(1000, 'Heartbeat timeout');
        return;
      }

      // Send ping
      try {
        this.send({ type: 'ping', payload: {} });
      } catch (error) {
        console.error('Failed to send heartbeat ping:', error);
      }
    }, this.config.heartbeatInterval);
  }

  private clearHeartbeat(): void {
    if (this.heartbeatIntervalId !== null) {
      clearInterval(this.heartbeatIntervalId);
      this.heartbeatIntervalId = null;
    }
  }

  private setState(newState: ConnectionState): void {
    if (this.state === newState) {
      return;
    }

    this.state = newState;
    console.log(`WebSocket state changed: ${newState}`);

    // Notify all state change handlers
    this.stateChangeHandlers.forEach(handler => {
      try {
        handler(newState);
      } catch (error) {
        console.error('Error in state change handler:', error);
      }
    });
  }

  private notifyError(error: Error): void {
    this.errorHandlers.forEach(handler => {
      try {
        handler(error);
      } catch (err) {
        console.error('Error in error handler:', err);
      }
    });
  }
}

/**
 * Create a WebSocket service instance
 */
export function createWebSocketService(config: WebSocketConfig): WebSocketService {
  return new WebSocketService(config);
}
