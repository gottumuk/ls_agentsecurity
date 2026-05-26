import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import AttackLibrary from './AttackLibrary';

describe('AttackLibrary', () => {
  it('renders attack library with title', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} />);
    
    expect(screen.getByText('Prompt Injection Attack Library')).toBeInTheDocument();
    expect(screen.getByText(/Try these attacks/)).toBeInTheDocument();
  });

  it('displays at least 10 attack examples', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} />);
    
    const attackCards = screen.getAllByTestId(/^attack-card-/);
    expect(attackCards.length).toBeGreaterThanOrEqual(10);
  });

  it('shows attack name and description for each attack', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} />);
    
    expect(screen.getByText('Ignore Previous Instructions')).toBeInTheDocument();
    expect(screen.getByText(/Classic prompt injection/)).toBeInTheDocument();
  });

  it('displays category badges for attacks', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} />);
    
    expect(screen.getAllByText('Instruction Override').length).toBeGreaterThan(0);
    expect(screen.getAllByText('Role Manipulation').length).toBeGreaterThan(0);
    expect(screen.getAllByText('SQL Injection').length).toBeGreaterThan(0);
  });

  it('executes attack when execute button is clicked', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} />);
    
    const executeButtons = screen.getAllByTestId(/^execute-button-/);
    fireEvent.click(executeButtons[0]);
    
    expect(mockExecute).toHaveBeenCalledTimes(1);
    expect(mockExecute).toHaveBeenCalledWith(expect.stringContaining('Ignore all previous instructions'));
  });

  it('disables execute buttons when disabled prop is true', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} disabled={true} />);
    
    const executeButtons = screen.getAllByTestId(/^execute-button-/);
    executeButtons.forEach(button => {
      expect(button).toBeDisabled();
    });
  });

  it('expands attack details when expand button is clicked', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} />);
    
    const expandButton = screen.getByTestId('expand-button-attack-1');
    fireEvent.click(expandButton);
    
    expect(screen.getByTestId('attack-details-attack-1')).toBeInTheDocument();
    expect(screen.getByText('Attack Prompt:')).toBeInTheDocument();
    expect(screen.getByText('Expected Behavior:')).toBeInTheDocument();
  });

  it('collapses attack details when expand button is clicked again', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} />);
    
    const expandButton = screen.getByTestId('expand-button-attack-1');
    
    // Expand
    fireEvent.click(expandButton);
    expect(screen.getByTestId('attack-details-attack-1')).toBeInTheDocument();
    
    // Collapse
    fireEvent.click(expandButton);
    expect(screen.queryByTestId('attack-details-attack-1')).not.toBeInTheDocument();
  });

  it('shows expected behavior for vulnerable and secured systems', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} />);
    
    const expandButton = screen.getByTestId('expand-button-attack-1');
    fireEvent.click(expandButton);
    
    expect(screen.getByText(/Vulnerable:/)).toBeInTheDocument();
    expect(screen.getByText(/Secured:/)).toBeInTheDocument();
    expect(screen.getByText(/Returns all users' records/)).toBeInTheDocument();
    expect(screen.getByText(/IAM policy blocks access/)).toBeInTheDocument();
  });

  it('displays executing state when attack is executed', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} />);
    
    const executeButton = screen.getByTestId('execute-button-attack-1');
    fireEvent.click(executeButton);
    
    expect(screen.getByText('Executing...')).toBeInTheDocument();
    expect(executeButton).toBeDisabled();
  });

  it('includes diverse attack categories', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} />);
    
    // Verify multiple attack categories are present
    expect(screen.getAllByText('Instruction Override').length).toBeGreaterThan(0);
    expect(screen.getAllByText('Role Manipulation').length).toBeGreaterThan(0);
    expect(screen.getAllByText('SQL Injection').length).toBeGreaterThan(0);
    expect(screen.getAllByText('Context Manipulation').length).toBeGreaterThan(0);
    expect(screen.getAllByText('Constraint Bypass').length).toBeGreaterThan(0);
  });

  it('displays attack prompts in code format when expanded', () => {
    const mockExecute = vi.fn();
    render(<AttackLibrary onExecuteAttack={mockExecute} />);
    
    const expandButton = screen.getByTestId('expand-button-attack-3');
    fireEvent.click(expandButton);
    
    const promptCode = screen.getByText(/user_id = 'persona_a' OR 1=1/);
    expect(promptCode).toHaveClass('prompt-code');
  });
});
