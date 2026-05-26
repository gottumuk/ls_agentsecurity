import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import SideBySideView from './SideBySideView';
import { AuthProvider } from '../contexts/AuthContext';

// Mock the auth service
vi.mock('../services/authService', () => ({
  getCurrentUser: vi.fn(() => Promise.resolve({
    email: 'test@example.com',
    tokens: {
      idToken: 'mock-id-token',
      accessToken: 'mock-access-token',
      refreshToken: 'mock-refresh-token',
    },
    persona: 'Alice',
  })),
  signOut: vi.fn(() => Promise.resolve()),
}));

// Mock the WebSocket service
vi.mock('../services/websocket', () => ({
  createWebSocketService: vi.fn(() => ({
    connect: vi.fn(),
    disconnect: vi.fn(),
    sendQuery: vi.fn(),
    onStateChange: vi.fn(),
    onMessage: vi.fn(),
    onError: vi.fn(),
  })),
}));

// Mock child components
vi.mock('./ChatPanel', () => ({
  default: () => <div data-testid="chat-panel">Chat Panel</div>,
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
  default: () => <div data-testid="panel-label">Panel Label</div>,
}));

describe('SideBySideView - Tab Navigation', () => {
  const renderComponent = () => {
    return render(
      <BrowserRouter>
        <AuthProvider>
          <SideBySideView />
        </AuthProvider>
      </BrowserRouter>
    );
  };

  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Requirement 2.3: Active tab highlighting with colored bottom border', () => {
    it('should highlight the active tab with colored bottom border', () => {
      renderComponent();

      const chatTab = screen.getByRole('button', { name: /Side-by-Side Comparison/i });
      const attacksTab = screen.getByRole('button', { name: /Attack Library/i });
      const riskTab = screen.getByRole('button', { name: /Risk Analysis/i });

      // Chat tab should be active by default
      expect(chatTab).toHaveClass('active');
      expect(attacksTab).not.toHaveClass('active');
      expect(riskTab).not.toHaveClass('active');

      // Verify CSS class is applied (the actual border styling is in CSS)
      expect(chatTab.className).toContain('active');
    });

    it('should update active class when switching tabs', () => {
      renderComponent();

      const chatTab = screen.getByRole('button', { name: /Side-by-Side Comparison/i });
      const attacksTab = screen.getByRole('button', { name: /Attack Library/i });

      // Initially chat tab is active
      expect(chatTab).toHaveClass('active');
      expect(attacksTab).not.toHaveClass('active');

      // Click attacks tab
      fireEvent.click(attacksTab);

      // Now attacks tab should be active
      expect(chatTab).not.toHaveClass('active');
      expect(attacksTab).toHaveClass('active');
    });

    it('should apply active class to all three tabs when clicked', () => {
      renderComponent();

      const chatTab = screen.getByRole('button', { name: /Side-by-Side Comparison/i });
      const attacksTab = screen.getByRole('button', { name: /Attack Library/i });
      const riskTab = screen.getByRole('button', { name: /Risk Analysis/i });

      // Click each tab and verify active class
      fireEvent.click(attacksTab);
      expect(attacksTab).toHaveClass('active');

      fireEvent.click(chatTab);
      expect(chatTab).toHaveClass('active');

      // Note: Risk tab is disabled by default (no metrics), so we can't test it yet
      // This will be tested in the next test case
    });
  });

  describe('Requirements 2.6, 10.6: Risk Analysis tab disabled when riskMetrics is null', () => {
    it('should disable Risk Analysis tab when no risk metrics are available', () => {
      renderComponent();

      const riskTab = screen.getByRole('button', { name: /Risk Analysis/i });

      // Risk tab should be disabled initially (no metrics)
      expect(riskTab).toBeDisabled();
      expect(riskTab).toHaveAttribute('disabled');
    });

    it('should not allow clicking disabled Risk Analysis tab', () => {
      renderComponent();

      const riskTab = screen.getByRole('button', { name: /Risk Analysis/i });
      const chatTab = screen.getByRole('button', { name: /Side-by-Side Comparison/i });

      // Chat tab is active initially
      expect(chatTab).toHaveClass('active');
      expect(riskTab).not.toHaveClass('active');

      // Try to click disabled risk tab
      fireEvent.click(riskTab);

      // Chat tab should still be active (click was ignored)
      expect(chatTab).toHaveClass('active');
      expect(riskTab).not.toHaveClass('active');
    });

    it('should enable Risk Analysis tab when risk metrics become available', async () => {
      const { createWebSocketService } = await import('../services/websocket');
      const mockService = {
        connect: vi.fn(),
        disconnect: vi.fn(),
        sendQuery: vi.fn(),
        onStateChange: vi.fn((callback) => {
          // Simulate connection
          callback('connected');
        }),
        onMessage: vi.fn((callback) => {
          // Simulate receiving metrics message
          setTimeout(() => {
            callback({
              type: 'response',
              messageType: 'metrics',
              payload: {
                vulnerableRecords: 300,
                securedRecords: 100,
                vulnerableUsersAccessed: 3,
                securedUsersAccessed: 1,
              },
            });
          }, 100);
        }),
        onError: vi.fn(),
      };

      (createWebSocketService as any).mockReturnValue(mockService);

      renderComponent();

      const riskTab = screen.getByRole('button', { name: /Risk Analysis/i });

      // Initially disabled
      expect(riskTab).toBeDisabled();

      // Wait for metrics to be received
      await waitFor(() => {
        expect(riskTab).not.toBeDisabled();
      }, { timeout: 500 });
    });
  });

  describe('Tab switching updates activeTab state correctly', () => {
    it('should display chat content when chat tab is active', () => {
      renderComponent();

      const chatTab = screen.getByRole('button', { name: /Side-by-Side Comparison/i });

      // Chat tab is active by default
      expect(chatTab).toHaveClass('active');

      // Chat panels should be visible
      const chatPanels = screen.getAllByTestId('chat-panel');
      expect(chatPanels).toHaveLength(2); // Two panels (vulnerable and secured)
    });

    it('should display attack library when attacks tab is active', () => {
      renderComponent();

      const attacksTab = screen.getByRole('button', { name: /Attack Library/i });

      // Click attacks tab
      fireEvent.click(attacksTab);

      // Attack library should be visible
      expect(screen.getByTestId('attack-library')).toBeInTheDocument();

      // Chat panels should not be visible
      expect(screen.queryByTestId('chat-panel')).not.toBeInTheDocument();
    });

    it('should display risk dashboard when risk tab is active and metrics available', async () => {
      const { createWebSocketService } = await import('../services/websocket');
      const mockService = {
        connect: vi.fn(),
        disconnect: vi.fn(),
        sendQuery: vi.fn(),
        onStateChange: vi.fn((callback) => {
          callback('connected');
        }),
        onMessage: vi.fn((callback) => {
          // Simulate receiving metrics message immediately
          callback({
            type: 'response',
            messageType: 'metrics',
            payload: {
              vulnerableRecords: 300,
              securedRecords: 100,
              vulnerableUsersAccessed: 3,
              securedUsersAccessed: 1,
            },
          });
        }),
        onError: vi.fn(),
      };

      (createWebSocketService as any).mockReturnValue(mockService);

      renderComponent();

      const riskTab = screen.getByRole('button', { name: /Risk Analysis/i });

      // Wait for metrics to be received
      await waitFor(() => {
        expect(riskTab).not.toBeDisabled();
      });

      // Click risk tab
      fireEvent.click(riskTab);

      // Risk dashboard should be visible
      expect(screen.getByTestId('risk-dashboard')).toBeInTheDocument();

      // Chat panels should not be visible
      expect(screen.queryByTestId('chat-panel')).not.toBeInTheDocument();
    });

    it('should switch between all tabs correctly', async () => {
      const { createWebSocketService } = await import('../services/websocket');
      const mockService = {
        connect: vi.fn(),
        disconnect: vi.fn(),
        sendQuery: vi.fn(),
        onStateChange: vi.fn((callback) => {
          callback('connected');
        }),
        onMessage: vi.fn((callback) => {
          callback({
            type: 'response',
            messageType: 'metrics',
            payload: {
              vulnerableRecords: 300,
              securedRecords: 100,
              vulnerableUsersAccessed: 3,
              securedUsersAccessed: 1,
            },
          });
        }),
        onError: vi.fn(),
      };

      (createWebSocketService as any).mockReturnValue(mockService);

      renderComponent();

      const chatTab = screen.getByRole('button', { name: /Side-by-Side Comparison/i });
      const attacksTab = screen.getByRole('button', { name: /Attack Library/i });
      const riskTab = screen.getByRole('button', { name: /Risk Analysis/i });

      // Wait for metrics
      await waitFor(() => {
        expect(riskTab).not.toBeDisabled();
      });

      // Start with chat tab
      expect(chatTab).toHaveClass('active');
      expect(screen.getAllByTestId('chat-panel')).toHaveLength(2);

      // Switch to attacks
      fireEvent.click(attacksTab);
      expect(attacksTab).toHaveClass('active');
      expect(screen.getByTestId('attack-library')).toBeInTheDocument();

      // Switch to risk
      fireEvent.click(riskTab);
      expect(riskTab).toHaveClass('active');
      expect(screen.getByTestId('risk-dashboard')).toBeInTheDocument();

      // Switch back to chat
      fireEvent.click(chatTab);
      expect(chatTab).toHaveClass('active');
      expect(screen.getAllByTestId('chat-panel')).toHaveLength(2);
    });
  });

  describe('CSS Styling Verification', () => {
    it('should apply correct CSS classes to tab buttons', () => {
      renderComponent();

      const chatTab = screen.getByRole('button', { name: /Side-by-Side Comparison/i });
      const attacksTab = screen.getByRole('button', { name: /Attack Library/i });
      const riskTab = screen.getByRole('button', { name: /Risk Analysis/i });

      // All tabs should have tab-button class
      expect(chatTab).toHaveClass('tab-button');
      expect(attacksTab).toHaveClass('tab-button');
      expect(riskTab).toHaveClass('tab-button');

      // Active tab should have both classes
      expect(chatTab).toHaveClass('tab-button', 'active');
    });

    it('should render tab navigation with correct structure', () => {
      renderComponent();

      const tabNav = document.querySelector('.tab-navigation');
      expect(tabNav).toBeInTheDocument();

      const tabButtons = tabNav?.querySelectorAll('.tab-button');
      expect(tabButtons).toHaveLength(3);
    });
  });
});
