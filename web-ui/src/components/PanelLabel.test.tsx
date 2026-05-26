import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import PanelLabel from './PanelLabel';

describe('PanelLabel', () => {
  // Feature: ui-layout-redesign, Example test for Requirements 4.1, 4.2, 4.3
  it('renders vulnerable panel label with correct content', () => {
    render(
      <PanelLabel
        type="vulnerable"
        icon="⚠️"
        title="Vulnerable Implementation"
        description="God-mode credentials"
      />
    );

    expect(screen.getByText('⚠️')).toBeInTheDocument();
    expect(screen.getByText('Vulnerable Implementation')).toBeInTheDocument();
    expect(screen.getByText('God-mode credentials')).toBeInTheDocument();
  });

  // Feature: ui-layout-redesign, Example test for Requirements 4.1, 4.2, 4.3
  it('renders secured panel label with correct content', () => {
    render(
      <PanelLabel
        type="secured"
        icon="🔒"
        title="Secured Implementation"
        description="IAM + RLS"
      />
    );

    expect(screen.getByText('🔒')).toBeInTheDocument();
    expect(screen.getByText('Secured Implementation')).toBeInTheDocument();
    expect(screen.getByText('IAM + RLS')).toBeInTheDocument();
  });

  // Feature: ui-layout-redesign, Example test for Requirement 4.4
  it('applies vulnerable-label class for vulnerable type', () => {
    const { container } = render(
      <PanelLabel
        type="vulnerable"
        icon="⚠️"
        title="Vulnerable Implementation"
        description="God-mode credentials"
      />
    );

    const labelDiv = container.querySelector('.panel-label');
    expect(labelDiv).toHaveClass('vulnerable-label');
  });

  // Feature: ui-layout-redesign, Example test for Requirement 4.5
  it('applies secured-label class for secured type', () => {
    const { container } = render(
      <PanelLabel
        type="secured"
        icon="🔒"
        title="Secured Implementation"
        description="IAM + RLS"
      />
    );

    const labelDiv = container.querySelector('.panel-label');
    expect(labelDiv).toHaveClass('secured-label');
  });

  // Feature: ui-layout-redesign, Example test for Requirement 4.6
  it('renders all elements with correct CSS classes', () => {
    const { container } = render(
      <PanelLabel
        type="vulnerable"
        icon="⚠️"
        title="Vulnerable Implementation"
        description="God-mode credentials"
      />
    );

    expect(container.querySelector('.label-icon')).toBeInTheDocument();
    expect(container.querySelector('.label-text')).toBeInTheDocument();
    expect(container.querySelector('.label-description')).toBeInTheDocument();
  });

  // Feature: ui-layout-redesign, Example test for Requirements 4.1, 4.2, 4.3
  it('renders with custom props', () => {
    render(
      <PanelLabel
        type="vulnerable"
        icon="🚨"
        title="Custom Title"
        description="Custom Description"
      />
    );

    expect(screen.getByText('🚨')).toBeInTheDocument();
    expect(screen.getByText('Custom Title')).toBeInTheDocument();
    expect(screen.getByText('Custom Description')).toBeInTheDocument();
  });
});
