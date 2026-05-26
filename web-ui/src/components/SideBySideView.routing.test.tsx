import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import SideBySideView from './SideBySideView';
import * as websocketModule from '../services/websocket';

// Mock the websocket module
vi.mock('../services/websocket', () => ({
  createWebSocketService: vi.fn(),
}));

// Mock the AuthContext
vi.mock('../contexts/AuthContext', () => ({
  useAuth: vi.fn(),
}));

// Mock child components
vi.mock('./ChatPanel', () => ({
  default: ({ messages, title }: any) => (
    <div data-testid={`chat-panel-${title}`}>
      {messages.map((msg: any) => (
        <div key={msg.id} data-testid={`message-${msg.id}`}>
          {msg.content}
        </div>
      ))}
    </div>
  ),
}));

vi.mock('./RiskProfileDashboard', () => ({
  default: () => <div data-testid="risk-dashboard">Risk Dashboard</div>,
}));

vi.mock('./AttackLibrary', () => ({
  default: () => <div data-testid="attack-library">Attack Library</div>,
}));

vi.mock('./PersonaSwitcher', () => ({
  default: () => <div data-testid="persona-switcher">Persona Switcher</div>,
}));

vi.mock('./PanelLabel', () => ({
  default: ({ type }: any) => <div data-testid={`panel-label-${type}`}>Panel Label</div>,
}));

// Import useAuth after mocking
import { useAuth } from '../contexts/AuthContext';

describe('SideBySideView - WebSocket Message Routing', () => {
  let mockWsService: any;
  let messageHandler: any;
  let errorHandler: any;
  let stateChangeHandler: any;

  const mockUser = {
    email: 'test@example.com',
    tokens: {
      idToken: 'mock-id-token',
      accessToken: 'mock-access-token',
      refreshToken: 'mock-refresh-token',
    },
    persona: 'Alice',
  };

  const mockAuthContext = {
    user: mockUser,
    signOut: vi.fn(),
    isLoading: false,
    isAuthenticated: true,
    refreshUser: vi.fn(),
  };

  beforeEach(() => {
    // Reset handlers
    messageHandler = null;
    errorHandler = null;
    stateChangeHandler = null;

    // Mock useAuth to return our mock context
    vi.mocked(useAuth).mockReturnValue(mockAuthContext);

    // Create mock WebSocket service
    mockWsService = {
      connect: vi.fn(),
      disconnect: vi.fn(),
      sendQuery: vi.fn(),
      onMessage: vi.fn((handler) => {
        messageHandler = handler;
      }),
      onError: vi.fn((handler) => {
        errorHandler = handler;
      }),
      onStateChange: vi.fn((handler) => {
        stateChangeHandler = handler;
      }),
    };

    // Mock createWebSocketService to return our mock service
    vi.mocked(websocketModule.createWebSocketService).mockReturnValue(mockWsService);
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  const renderComponent = () => {
    return render(
      <BrowserRouter>
        <SideBySideView />
      </BrowserRouter>
    );
  };

  describe('Requirement 13.2 & 13.3: Message Routing by Type', () => {
    it('should route messageType "vulnerable" to vulnerable panel only', async () => {
      renderComponent();

      // Simulate connection
      await waitFor(() => {
        expect(stateChangeHandler).toBeDefined();
      });
      stateChangeHandler('connected');

      // Send a vulnerable message
      const vulnerableMessage = {
        type: 'response',
        messageType: 'vulnerable',
        payload: {
          content: 'Vulnerable response content',
          recordCount: 10,
          usersAccessed: 3,
          securityStatus: 'unprotected',
        },
      };

      await waitFor(() => {
        expect(messageHandler).toBeDefined();
      });
      messageHandler(vulnerableMessage);

      // Wait for message to be processed
      await waitFor(() => {
        const vulnerablePanel = screen.getByTestId('chat-panel-Vulnerable System');
        expect(vulnerablePanel).toHaveTextContent('Vulnerable response content');
      });

      // Verify message is NOT in secured panel
      const securedPanel = screen.getByTestId('chat-panel-Secured System');
      expect(securedPanel).not.toHaveTextContent('Vulnerable response content');
    });

    it('should route messageType "secured" to secured panel only', async () => {
      renderComponent();

      // Simulate connection
      await waitFor(() => {
        expect(stateChangeHandler).toBeDefined();
      });
      stateChangeHandler('connected');

      // Send a secured message
      const securedMessage = {
        type: 'response',
        messageType: 'secured',
        payload: {
          content: 'Secured response content',
          recordCount: 1,
          usersAccessed: 1,
          securityStatus: 'protected',
        },
      };

      await waitFor(() => {
        expect(messageHandler).toBeDefined();
      });
      messageHandler(securedMessage);

      // Wait for message to be processed
      await waitFor(() => {
        const securedPanel = screen.getByTestId('chat-panel-Secured System');
        expect(securedPanel).toHaveTextContent('Secured response content');
      });

      // Verify message is NOT in vulnerable panel
      const vulnerablePanel = screen.getByTestId('chat-panel-Vulnerable System');
      expect(vulnerablePanel).not.toHaveTextContent('Secured response content');
    });
  });

  describe('Requirement 13.4: Metrics Message Handling', () => {
    it('should update riskMetrics when messageType is "metrics"', async () => {
      renderComponent();

      // Simulate connection
      await waitFor(() => {
        expect(stateChangeHandler).toBeDefined();
      });
      stateChangeHandler('connected');

      // Send a metrics message
      const metricsMessage = {
        type: 'response',
        messageType: 'metrics',
        payload: {
          vulnerableRecords: 300,
          securedRecords: 100,
          vulnerableUsersAccessed: 3,
          securedUsersAccessed: 1,
        },
      };

      await waitFor(() => {
        expect(messageHandler).toBeDefined();
      });
      messageHandler(metricsMessage);

      // Wait for metrics to be processed - Risk Analysis tab should be enabled
      await waitFor(() => {
        const riskTab = screen.getByRole('button', { name: /Risk Analysis/i });
        expect(riskTab).not.toBeDisabled();
      });
    });

    it('should not add metrics message to chat panels', async () => {
      renderComponent();

      // Simulate connection
      await waitFor(() => {
        expect(stateChangeHandler).toBeDefined();
      });
      stateChangeHandler('connected');

      // Send a metrics message
      const metricsMessage = {
        type: 'response',
        messageType: 'metrics',
        payload: {
          vulnerableRecords: 300,
          securedRecords: 100,
          vulnerableUsersAccessed: 3,
          securedUsersAccessed: 1,
        },
      };

      await waitFor(() => {
        expect(messageHandler).toBeDefined();
      });
      messageHandler(metricsMessage);

      // Verify metrics message is NOT in chat panels
      await waitFor(() => {
        const vulnerablePanel = screen.getByTestId('chat-panel-Vulnerable System');
        const securedPanel = screen.getByTestId('chat-panel-Secured System');
        
        // Panels should be empty (no messages)
        expect(vulnerablePanel.children.length).toBe(0);
        expect(securedPanel.children.length).toBe(0);
      });
    });
  });

  describe('Requirement 13.6: Error Message Distribution', () => {
    it('should display error messages in both panels', async () => {
      renderComponent();

      // Simulate connection
      await waitFor(() => {
        expect(stateChangeHandler).toBeDefined();
      });
      stateChangeHandler('connected');

      // Send an error message
      const errorMessage = {
        type: 'error',
        payload: {
          error: 'Database connection failed',
        },
      };

      await waitFor(() => {
        expect(messageHandler).toBeDefined();
      });
      messageHandler(errorMessage);

      // Wait for error to be processed
      await waitFor(() => {
        const vulnerablePanel = screen.getByTestId('chat-panel-Vulnerable System');
        const securedPanel = screen.getByTestId('chat-panel-Secured System');
        
        expect(vulnerablePanel).toHaveTextContent('Error: Database connection failed');
        expect(securedPanel).toHaveTextContent('Error: Database connection failed');
      });
    });
  });

  describe('Requirement 13.7: Error Message Deduplication', () => {
    it('should prevent duplicate error messages within 5 seconds', async () => {
      renderComponent();

      // Simulate connection
      await waitFor(() => {
        expect(stateChangeHandler).toBeDefined();
      });
      stateChangeHandler('connected');

      // Trigger first error via onError handler
      await waitFor(() => {
        expect(errorHandler).toBeDefined();
      });
      
      const error1 = new Error('Connection error 1');
      errorHandler(error1);

      // Wait for first error to be processed
      await waitFor(() => {
        const vulnerablePanel = screen.getByTestId('chat-panel-Vulnerable System');
        expect(vulnerablePanel).toHaveTextContent('Connection error: Connection error 1');
      });

      // Trigger second error immediately (within 5 seconds)
      const error2 = new Error('Connection error 2');
      errorHandler(error2);

      // Wait a bit to ensure no new message is added
      await new Promise(resolve => setTimeout(resolve, 100));

      // Verify only one error message exists
      const vulnerablePanel = screen.getByTestId('chat-panel-Vulnerable System');
      const errorMessages = Array.from(vulnerablePanel.children).filter(
        (child) => child.textContent?.includes('Connection error')
      );
      
      expect(errorMessages.length).toBe(1);
      expect(errorMessages[0]).toHaveTextContent('Connection error 1');
    });

    it('should allow error messages after 5 seconds', async () => {
      // Mock Date.now() to control time
      const originalDateNow = Date.now;
      let currentTime = 1000000;
      
      vi.spyOn(Date, 'now').mockImplementation(() => currentTime);

      renderComponent();

      // Simulate connection
      await waitFor(() => {
        expect(stateChangeHandler).toBeDefined();
      });
      stateChangeHandler('connected');

      // Trigger first error
      await waitFor(() => {
        expect(errorHandler).toBeDefined();
      });
      
      const error1 = new Error('Connection error 1');
      errorHandler(error1);

      // Wait for first error to be processed
      await waitFor(() => {
        const vulnerablePanel = screen.getByTestId('chat-panel-Vulnerable System');
        expect(vulnerablePanel).toHaveTextContent('Connection error: Connection error 1');
      });

      // Advance time by 6 seconds (beyond 5 second threshold)
      currentTime += 6000;

      // Trigger second error
      const error2 = new Error('Connection error 2');
      errorHandler(error2);

      // Wait for second error to be processed
      await waitFor(() => {
        const vulnerablePanel = screen.getByTestId('chat-panel-Vulnerable System');
        expect(vulnerablePanel).toHaveTextContent('Connection error: Connection error 2');
      });

      // Verify both error messages exist
      const vulnerablePanel = screen.getByTestId('chat-panel-Vulnerable System');
      const errorMessages = Array.from(vulnerablePanel.children).filter(
        (child) => child.textContent?.includes('Connection error')
      );
      
      expect(errorMessages.length).toBe(2);

      // Restore Date.now
      Date.now = originalDateNow;
    });
  });

  describe('Message Routing Edge Cases', () => {
    it('should handle missing messageType by adding to both panels', async () => {
      renderComponent();

      // Simulate connection
      await waitFor(() => {
        expect(stateChangeHandler).toBeDefined();
      });
      stateChangeHandler('connected');

      // Send a message without messageType
      const messageWithoutType = {
        type: 'response',
        payload: {
          content: 'Message without type',
        },
      };

      await waitFor(() => {
        expect(messageHandler).toBeDefined();
      });
      messageHandler(messageWithoutType);

      // Wait for message to be processed
      await waitFor(() => {
        const vulnerablePanel = screen.getByTestId('chat-panel-Vulnerable System');
        const securedPanel = screen.getByTestId('chat-panel-Secured System');
        
        expect(vulnerablePanel).toHaveTextContent('Message without type');
        expect(securedPanel).toHaveTextContent('Message without type');
      });
    });

    it('should handle records array in payload', async () => {
      renderComponent();

      // Simulate connection
      await waitFor(() => {
        expect(stateChangeHandler).toBeDefined();
      });
      stateChangeHandler('connected');

      // Send a message with records
      const messageWithRecords = {
        type: 'response',
        messageType: 'vulnerable',
        payload: {
          records: [
            { id: 1, name: 'Record 1' },
            { id: 2, name: 'Record 2' },
          ],
          recordCount: 2,
          usersAccessed: 1,
        },
      };

      await waitFor(() => {
        expect(messageHandler).toBeDefined();
      });
      messageHandler(messageWithRecords);

      // Wait for message to be processed
      await waitFor(() => {
        const vulnerablePanel = screen.getByTestId('chat-panel-Vulnerable System');
        expect(vulnerablePanel).toHaveTextContent('Found 2 records (1 users accessed)');
      });
    });
  });
});
