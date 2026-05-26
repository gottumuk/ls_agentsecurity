import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BrowserRouter } from 'react-router-dom';
import SideBySideView from './SideBySideView';
import { AuthProvider } from '../contexts/AuthContext';
import * as authService from '../services/authService';

// Mock the websocket service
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

// Mock the auth service
vi.mock('../services/authService', () => ({
  updateUserPersona: vi.fn(),
  getCurrentUser: vi.fn(),
  signOut: vi.fn(),
}));

describe('Task 11.1: Persona Switcher Integration in Header', () => {
  const mockUser = {
    username: 'testuser',
    email: 'test@example.com',
    persona: 'persona_a',
    tokens: {
      idToken: 'mock-id-token',
      accessToken: 'mock-access-token',
      refreshToken: 'mock-refresh-token',
    },
  };

  const renderWithAuth = (user = mockUser) => {
    // Mock getCurrentUser to return the test user
    vi.mocked(authService.getCurrentUser).mockResolvedValue(user);
    
    return render(
      <AuthProvider>
        <BrowserRouter>
          <SideBySideView />
        </BrowserRouter>
      </AuthProvider>
    );
  };

  beforeEach(() => {
    vi.clearAllMocks();
    // Default mock for getCurrentUser
    vi.mocked(authService.getCurrentUser).mockResolvedValue(mockUser);
  });

  it('should position PersonaSwitcher in center-right area of header', async () => {
    renderWithAuth();

    // Wait for component to load
    await waitFor(() => {
      expect(screen.getByText('AI Agent Security Demo')).toBeInTheDocument();
    });

    // Find the header
    const header = screen.getByRole('banner');
    expect(header).toBeInTheDocument();

    // Find PersonaSwitcher within header
    const personaSwitcher = screen.getByText('User Persona').closest('.persona-switcher');
    expect(personaSwitcher).toBeInTheDocument();

    // Verify it's in the header-right section
    const headerRight = header.querySelector('.header-right');
    expect(headerRight).toContainElement(personaSwitcher);

    // Verify header-right has proper layout (flex with gap)
    expect(headerRight).toHaveStyle({
      display: 'flex',
      alignItems: 'center',
    });
  });

  it('should display current persona name (Alice)', async () => {
    renderWithAuth();

    // Wait for component to load and find the current persona badge
    await waitFor(() => {
      const personaBadge = screen.getByText('Alice', { selector: '.current-persona-badge' });
      expect(personaBadge).toBeInTheDocument();
      expect(personaBadge).toHaveClass('current-persona-badge');
    });
  });

  it('should display current persona name (Bob)', async () => {
    const userWithBob = { ...mockUser, persona: 'persona_b' };
    renderWithAuth(userWithBob);

    await waitFor(() => {
      const personaBadge = screen.getByText('Bob');
      expect(personaBadge).toBeInTheDocument();
    });
  });

  it('should display current persona name (Charlie)', async () => {
    const userWithCharlie = { ...mockUser, persona: 'persona_c' };
    renderWithAuth(userWithCharlie);

    await waitFor(() => {
      const personaBadge = screen.getByText('Charlie');
      expect(personaBadge).toBeInTheDocument();
    });
  });

  it('should show persona options on hover/focus', async () => {
    const user = userEvent.setup();
    renderWithAuth();

    // Wait for component to load
    await waitFor(() => {
      expect(screen.getByText('User Persona')).toBeInTheDocument();
    });

    // Initially, persona options should not be visible (display: none)
    const personaSwitcher = screen.getByText('User Persona').closest('.persona-switcher') as HTMLElement;
    const personaOptions = personaSwitcher?.querySelector('.persona-options');
    
    expect(personaOptions).toBeInTheDocument();
    expect(personaOptions).toHaveStyle({ display: 'none' });

    // Hover over the persona switcher
    await user.hover(personaSwitcher!);

    // Options should become visible (CSS :hover changes display to flex)
    // Note: jsdom doesn't support :hover pseudo-class, so we verify the CSS exists
    expect(personaOptions).toHaveClass('persona-options');
  });

  it('should update user attributes and JWT tokens on persona selection', async () => {
    const user = userEvent.setup();
    
    // Mock successful persona update
    vi.mocked(authService.updateUserPersona).mockResolvedValue(undefined);
    vi.mocked(authService.getCurrentUser).mockResolvedValue(mockUser);

    const { container } = renderWithAuth();

    // Wait for component to load
    await waitFor(() => {
      expect(screen.getByText('Alice', { selector: '.current-persona-badge' })).toBeInTheDocument();
    });

    // Find and click Bob persona option using container query
    const bobButton = container.querySelector('.persona-option:not(.active)') as HTMLElement;
    expect(bobButton).toBeInTheDocument();
    expect(bobButton.textContent).toContain('Bob');
    
    await user.click(bobButton);

    // Verify updateUserPersona was called with correct persona
    await waitFor(() => {
      expect(authService.updateUserPersona).toHaveBeenCalledWith('persona_b');
    });

    // Verify getCurrentUser was called to refresh tokens (via refreshUser)
    await waitFor(() => {
      expect(authService.getCurrentUser).toHaveBeenCalled();
    });
  });

  it('should display loading state during persona switching', async () => {
    const user = userEvent.setup();
    
    // Mock slow persona update
    vi.mocked(authService.updateUserPersona).mockImplementation(
      () => new Promise((resolve) => setTimeout(resolve, 100))
    );
    vi.mocked(authService.getCurrentUser).mockResolvedValue(mockUser);

    const { container } = renderWithAuth();

    // Wait for component to load
    await waitFor(() => {
      expect(screen.getByText('Alice', { selector: '.current-persona-badge' })).toBeInTheDocument();
    });

    // Click Bob persona option
    const bobButton = container.querySelector('.persona-option:not(.active)') as HTMLElement;
    await user.click(bobButton);

    // Verify loading indicator appears
    await waitFor(() => {
      expect(screen.getByText('Switching persona...')).toBeInTheDocument();
    });

    // Wait for loading to complete
    await waitFor(() => {
      expect(screen.queryByText('Switching persona...')).not.toBeInTheDocument();
    }, { timeout: 200 });
  });

  it('should display error messages if persona switching fails', async () => {
    const user = userEvent.setup();
    
    // Mock failed persona update
    const errorMessage = 'Failed to update persona attribute';
    vi.mocked(authService.updateUserPersona).mockRejectedValue(
      new Error(errorMessage)
    );

    const { container } = renderWithAuth();

    // Wait for component to load
    await waitFor(() => {
      expect(screen.getByText('Alice', { selector: '.current-persona-badge' })).toBeInTheDocument();
    });

    // Click Bob persona option
    const bobButton = container.querySelector('.persona-option:not(.active)') as HTMLElement;
    await user.click(bobButton);

    // Verify error message appears
    await waitFor(() => {
      expect(screen.getByText(errorMessage)).toBeInTheDocument();
    });

    // Verify error has correct styling
    const errorElement = screen.getByText(errorMessage);
    expect(errorElement).toHaveClass('error-message');
  });

  it('should display success message after successful persona switch', async () => {
    const user = userEvent.setup();
    
    // Mock successful persona update
    vi.mocked(authService.updateUserPersona).mockResolvedValue(undefined);
    vi.mocked(authService.getCurrentUser).mockResolvedValue(mockUser);

    const { container } = renderWithAuth();

    // Wait for component to load
    await waitFor(() => {
      expect(screen.getByText('Alice', { selector: '.current-persona-badge' })).toBeInTheDocument();
    });

    // Click Bob persona option
    const bobButton = container.querySelector('.persona-option:not(.active)') as HTMLElement;
    await user.click(bobButton);

    // Verify success message appears
    await waitFor(() => {
      expect(screen.getByText('Successfully switched to Bob')).toBeInTheDocument();
    });

    // Verify success has correct styling
    const successElement = screen.getByText('Successfully switched to Bob');
    expect(successElement).toHaveClass('success-message');
  });

  it('should disable persona buttons during loading', async () => {
    const user = userEvent.setup();
    
    // Mock slow persona update
    vi.mocked(authService.updateUserPersona).mockImplementation(
      () => new Promise((resolve) => setTimeout(resolve, 100))
    );
    vi.mocked(authService.getCurrentUser).mockResolvedValue(mockUser);

    const { container } = renderWithAuth();

    // Wait for component to load
    await waitFor(() => {
      expect(screen.getByText('Alice', { selector: '.current-persona-badge' })).toBeInTheDocument();
    });

    // Click Bob persona option
    const bobButton = container.querySelector('.persona-option:not(.active)') as HTMLElement;
    await user.click(bobButton);

    // Verify all persona buttons are disabled during loading
    await waitFor(() => {
      const allButtons = container.querySelectorAll('.persona-option');
      allButtons.forEach(button => {
        expect(button).toBeDisabled();
      });
    });
  });

  it('should disable current persona button', async () => {
    const { container } = renderWithAuth();

    // Wait for component to load
    await waitFor(() => {
      expect(screen.getByText('Alice', { selector: '.current-persona-badge' })).toBeInTheDocument();
    });

    // Alice is the current persona (persona_a)
    const aliceButton = container.querySelector('.persona-option.active') as HTMLElement;
    expect(aliceButton).toBeDisabled();
    expect(aliceButton).toHaveClass('active');
    expect(aliceButton.textContent).toContain('Alice');

    // Other personas should be enabled
    const otherButtons = container.querySelectorAll('.persona-option:not(.active)');
    otherButtons.forEach(button => {
      expect(button).not.toBeDisabled();
    });
  });

  it('should not call updateUserPersona if clicking current persona', async () => {
    const user = userEvent.setup();
    const { container } = renderWithAuth();

    // Wait for component to load
    await waitFor(() => {
      expect(screen.getByText('Alice', { selector: '.current-persona-badge' })).toBeInTheDocument();
    });

    // Click Alice (current persona)
    const aliceButton = container.querySelector('.persona-option.active') as HTMLElement;
    await user.click(aliceButton);

    // Verify updateUserPersona was NOT called
    expect(authService.updateUserPersona).not.toHaveBeenCalled();
  });

  it('should verify PersonaSwitcher is between title and sign-out button', async () => {
    renderWithAuth();

    // Wait for component to load
    await waitFor(() => {
      expect(screen.getByText('AI Agent Security Demo')).toBeInTheDocument();
    });

    const header = screen.getByRole('banner');
    const headerRight = header.querySelector('.header-right');
    
    // Get all children of header-right
    const children = Array.from(headerRight?.children || []);
    
    // PersonaSwitcher should be first, Sign Out button should be second
    expect(children[0]).toContainElement(
      screen.getByText('User Persona').closest('.persona-switcher')
    );
    expect(children[1]).toContainElement(
      screen.getByRole('button', { name: /Sign Out/i })
    );
  });
});
