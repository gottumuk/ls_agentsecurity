import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import PersonaSwitcher from './PersonaSwitcher';
import { useAuth } from '../contexts/AuthContext';
import * as authService from '../services/authService';

// Mock the AuthContext
vi.mock('../contexts/AuthContext', () => ({
  useAuth: vi.fn(),
}));

// Mock the authService
vi.mock('../services/authService', () => ({
  updateUserPersona: vi.fn(),
}));

describe('PersonaSwitcher', () => {
  const mockRefreshUser = vi.fn();
  const mockUpdateUserPersona = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    (authService.updateUserPersona as any) = mockUpdateUserPersona;
  });

  it('renders with current persona', () => {
    (useAuth as any).mockReturnValue({
      user: { username: 'test', email: 'test@example.com', persona: 'persona_a', tokens: {} },
      refreshUser: mockRefreshUser,
    });

    render(<PersonaSwitcher />);

    expect(screen.getByText('User Persona')).toBeInTheDocument();
    expect(screen.getAllByText('Alice').length).toBeGreaterThan(0);
    expect(screen.getAllByText('Bob').length).toBeGreaterThan(0);
    expect(screen.getAllByText('Charlie').length).toBeGreaterThan(0);
  });

  it('displays current persona badge', () => {
    (useAuth as any).mockReturnValue({
      user: { username: 'test', email: 'test@example.com', persona: 'persona_b', tokens: {} },
      refreshUser: mockRefreshUser,
    });

    render(<PersonaSwitcher />);

    const badge = screen.getByRole('heading', { level: 3 }).parentElement?.querySelector('.current-persona-badge');
    expect(badge).toHaveTextContent('Bob');
  });

  it('switches persona when button clicked', async () => {
    mockUpdateUserPersona.mockResolvedValue(undefined);
    mockRefreshUser.mockResolvedValue(undefined);

    (useAuth as any).mockReturnValue({
      user: { username: 'test', email: 'test@example.com', persona: 'persona_a', tokens: {} },
      refreshUser: mockRefreshUser,
    });

    render(<PersonaSwitcher />);

    // Find and click the Bob persona button
    const bobButton = screen.getByText('Persona B - 100 records').closest('button');
    fireEvent.click(bobButton!);

    await waitFor(() => {
      expect(mockUpdateUserPersona).toHaveBeenCalledWith('persona_b');
      expect(mockRefreshUser).toHaveBeenCalled();
    });
  });

  it('displays success message after switching', async () => {
    mockUpdateUserPersona.mockResolvedValue(undefined);
    mockRefreshUser.mockResolvedValue(undefined);

    (useAuth as any).mockReturnValue({
      user: { username: 'test', email: 'test@example.com', persona: 'persona_a', tokens: {} },
      refreshUser: mockRefreshUser,
    });

    render(<PersonaSwitcher />);

    const charlieButton = screen.getByText('Persona C - 100 records with PII').closest('button');
    fireEvent.click(charlieButton!);

    await waitFor(() => {
      expect(screen.getByText('Successfully switched to Charlie')).toBeInTheDocument();
    });
  });

  it('displays error message on failure', async () => {
    mockUpdateUserPersona.mockRejectedValue(new Error('Update failed'));

    (useAuth as any).mockReturnValue({
      user: { username: 'test', email: 'test@example.com', persona: 'persona_a', tokens: {} },
      refreshUser: mockRefreshUser,
    });

    render(<PersonaSwitcher />);

    const bobButton = screen.getByText('Persona B - 100 records').closest('button');
    fireEvent.click(bobButton!);

    await waitFor(() => {
      expect(screen.getByText('Update failed')).toBeInTheDocument();
    });
  });

  it('disables buttons while loading', async () => {
    mockUpdateUserPersona.mockImplementation(() => new Promise(() => {})); // Never resolves

    (useAuth as any).mockReturnValue({
      user: { username: 'test', email: 'test@example.com', persona: 'persona_a', tokens: {} },
      refreshUser: mockRefreshUser,
    });

    render(<PersonaSwitcher />);

    const bobButton = screen.getByText('Persona B - 100 records').closest('button');
    fireEvent.click(bobButton!);

    await waitFor(() => {
      expect(screen.getByText('Switching persona...')).toBeInTheDocument();
    });

    // All persona buttons should be disabled
    const aliceButton = screen.getByText('Persona A - 100 records').closest('button');
    const bobBtn = screen.getByText('Persona B - 100 records').closest('button');
    const charlieButton = screen.getByText('Persona C - 100 records with PII').closest('button');
    
    expect(aliceButton).toBeDisabled();
    expect(bobBtn).toBeDisabled();
    expect(charlieButton).toBeDisabled();
  });

  it('does not switch if already on selected persona', () => {
    (useAuth as any).mockReturnValue({
      user: { username: 'test', email: 'test@example.com', persona: 'persona_a', tokens: {} },
      refreshUser: mockRefreshUser,
    });

    render(<PersonaSwitcher />);

    const aliceButton = screen.getByText('Persona A - 100 records').closest('button');
    fireEvent.click(aliceButton!);

    expect(mockUpdateUserPersona).not.toHaveBeenCalled();
    expect(mockRefreshUser).not.toHaveBeenCalled();
  });

  it('defaults to persona_a if no persona set', () => {
    (useAuth as any).mockReturnValue({
      user: { username: 'test', email: 'test@example.com', tokens: {} },
      refreshUser: mockRefreshUser,
    });

    render(<PersonaSwitcher />);

    const badge = screen.getByRole('heading', { level: 3 }).parentElement?.querySelector('.current-persona-badge');
    expect(badge).toHaveTextContent('Alice');
  });
});
