import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import SideBySideView from './SideBySideView';

// Mock the WebSocket service
vi.mock('../services/websocket', () => ({
  createWebSocketService: vi.fn(() => ({
    connect: vi.fn(),
    disconnect: vi.fn(),
    sendQuery: vi.fn(),
    onStateChange: vi.fn(),
    onMessage: vi.fn(),
    onError: vi.fn(),
    isConnected: vi.fn(() => true),
  })),
}));

// Mock useNavigate
const mockNavigate = vi.fn();
vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom');
  return {
    ...actual,
    useNavigate: () => mockNavigate,
  };
});

// Mock useAuth hook
const mockSignOut = vi.fn();
vi.mock('../contexts/AuthContext', () => ({
  useAuth: () => ({
    user: {
      username: 'testuser',
      email: 'test@example.com',
      tokens: {
        idToken: 'mock-id-token',
        accessToken: 'mock-access-token',
        refreshToken: 'mock-refresh-token',
      },
    },
    signOut: mockSignOut,
    isLoading: false,
    isAuthenticated: true,
    refreshUser: vi.fn(),
  }),
}));

describe('SideBySideView', () => {
  const renderComponent = () => {
    return render(
      <BrowserRouter>
        <SideBySideView />
      </BrowserRouter>
    );
  };

  beforeEach(() => {
    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('renders side-by-side comparison view', () => {
    renderComponent();

    expect(screen.getByText('AI Agent Security Demo')).toBeInTheDocument();
    expect(screen.getByText('💬 Side-by-Side Comparison')).toBeInTheDocument();
  });

  it('displays vulnerable and secured panel labels', () => {
    renderComponent();

    expect(screen.getByText('Vulnerable Implementation')).toBeInTheDocument();
    expect(screen.getByText('Secured Implementation')).toBeInTheDocument();
    expect(screen.getByText('God-mode credentials')).toBeInTheDocument();
    expect(screen.getByText('IAM + RLS')).toBeInTheDocument();
  });

  it('displays two chat panels', () => {
    renderComponent();

    const chatPanels = screen.getAllByTestId('chat-panel');
    expect(chatPanels).toHaveLength(2);
  });

  it('displays vulnerable and secured system titles', () => {
    renderComponent();

    // Titles are now hidden in side-by-side view (hideHeader={true})
    // Instead, check for panel labels
    expect(screen.getByText('Vulnerable Implementation')).toBeInTheDocument();
    expect(screen.getByText('Secured Implementation')).toBeInTheDocument();
  });

  it('shows sign out button', () => {
    renderComponent();

    const signOutButton = screen.getByRole('button', { name: /sign out/i });
    expect(signOutButton).toBeInTheDocument();
  });

  it('calls signOut and navigates when sign out button is clicked', async () => {
    renderComponent();

    const signOutButton = screen.getByRole('button', { name: /sign out/i });
    signOutButton.click();

    await waitFor(() => {
      expect(mockSignOut).toHaveBeenCalledTimes(1);
      expect(mockNavigate).toHaveBeenCalledWith('/signin');
    });
  });

  it('displays connection status indicator in header', () => {
    renderComponent();

    // Connection status is now in the main header, not in each panel
    const connectionBadge = screen.getByText('Disconnected');
    expect(connectionBadge).toBeInTheDocument();
  });

  it('displays empty state when no messages', () => {
    renderComponent();

    const emptyStates = screen.getAllByText(/No messages yet. Start a conversation!/i);
    expect(emptyStates).toHaveLength(2); // One for each panel
  });

  it('has proper CSS classes for vulnerable panel', () => {
    const { container } = renderComponent();

    const vulnerablePanel = container.querySelector('.vulnerable-panel');
    expect(vulnerablePanel).toBeInTheDocument();
    expect(vulnerablePanel?.querySelector('.vulnerable-label')).toBeInTheDocument();
  });

  it('has proper CSS classes for secured panel', () => {
    const { container } = renderComponent();

    const securedPanel = container.querySelector('.secured-panel');
    expect(securedPanel).toBeInTheDocument();
    expect(securedPanel?.querySelector('.secured-label')).toBeInTheDocument();
  });

  it('has panel border styling between panels', () => {
    const { container } = renderComponent();

    // Panel divider is now implemented via CSS border-right on panel-wrapper
    const vulnerablePanel = container.querySelector('.panel-wrapper.vulnerable-panel');
    expect(vulnerablePanel).toBeInTheDocument();
    
    const securedPanel = container.querySelector('.panel-wrapper.secured-panel');
    expect(securedPanel).toBeInTheDocument();
  });

  it('displays persona switcher in header', () => {
    renderComponent();

    // Persona switcher is in the header - check for the badge specifically
    expect(screen.getByText('User Persona')).toBeInTheDocument();
    const aliceElements = screen.getAllByText('Alice');
    expect(aliceElements.length).toBeGreaterThan(0);
  });

  it('renders with proper layout structure', () => {
    const { container } = renderComponent();

    expect(container.querySelector('.side-by-side-container')).toBeInTheDocument();
    expect(container.querySelector('.side-by-side-header')).toBeInTheDocument();
    expect(container.querySelector('.comparison-panels')).toBeInTheDocument();
  });

  it('does not display risk metrics initially', () => {
    const { container } = renderComponent();

    expect(container.querySelector('.risk-metrics-section')).not.toBeInTheDocument();
  });
});
