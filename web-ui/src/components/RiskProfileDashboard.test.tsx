import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import '@testing-library/jest-dom';
import { RiskProfileDashboard } from './RiskProfileDashboard';

describe('RiskProfileDashboard', () => {
  it('renders with default metrics', () => {
    render(<RiskProfileDashboard />);
    
    expect(screen.getByText('Risk Profile Analysis')).toBeInTheDocument();
    expect(screen.getByText('Risk Reduction')).toBeInTheDocument();
  });

  it('displays risk reduction percentage', () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 2,
      totalRecords: 300,
      vulnerableUsersAccessed: 3,
      securedUsersAccessed: 1,
      totalUsers: 3
    };

    const { container } = render(<RiskProfileDashboard metrics={metrics} />);
    
    // Risk reduction should be (100 - 2) / 100 * 100 = 98%
    // Check in the risk reduction card specifically
    const riskCard = container.querySelector('.risk-reduction-card');
    expect(riskCard).toBeInTheDocument();
    expect(riskCard?.textContent).toContain('98.0%');
  });

  it('displays vulnerable system metrics', () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 1,
      totalRecords: 300,
      vulnerableUsersAccessed: 3,
      securedUsersAccessed: 1,
      totalUsers: 3
    };

    const { container } = render(<RiskProfileDashboard metrics={metrics} />);
    
    // Check in the metric card specifically
    const vulnerableCard = container.querySelector('.metric-card.metric-vulnerable');
    expect(vulnerableCard).toBeInTheDocument();
    expect(vulnerableCard?.textContent).toContain('Vulnerable System');
    expect(vulnerableCard?.textContent).toContain('100%');
    expect(vulnerableCard?.textContent).toContain('3 / 3');
  });

  it('displays secured system metrics', () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 1,
      totalRecords: 300,
      vulnerableUsersAccessed: 3,
      securedUsersAccessed: 1,
      totalUsers: 3
    };

    const { container } = render(<RiskProfileDashboard metrics={metrics} />);
    
    // Check in the metric card specifically
    const securedCard = container.querySelector('.metric-card.metric-secured');
    expect(securedCard).toBeInTheDocument();
    expect(securedCard?.textContent).toContain('Secured System');
    expect(securedCard?.textContent).toContain('<1%');
    expect(securedCard?.textContent).toContain('1 / 3');
  });

  it('displays bar charts with correct widths', () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 5,
      totalRecords: 300,
      vulnerableUsersAccessed: 3,
      securedUsersAccessed: 1,
      totalUsers: 3
    };

    const { container } = render(<RiskProfileDashboard metrics={metrics} />);
    
    const bars = container.querySelectorAll('.bar');
    expect(bars).toHaveLength(2);
    
    // Vulnerable bar should be 100% width
    const vulnerableBar = bars[0] as HTMLElement;
    expect(vulnerableBar.style.width).toBe('100%');
    
    // Secured bar should be ~33% width (1 of 3 users)
    const securedBar = bars[1] as HTMLElement;
    expect(securedBar.style.width).toContain('33');
  });

  it('calculates risk reduction correctly for various scenarios', () => {
    // Scenario 1: 95% reduction
    const metrics1 = {
      vulnerableExposure: 100,
      securedExposure: 5,
      totalRecords: 1000,
      vulnerableUsersAccessed: 10,
      securedUsersAccessed: 1,
      totalUsers: 10
    };

    const { rerender, container } = render(<RiskProfileDashboard metrics={metrics1} />);
    let riskCard = container.querySelector('.risk-reduction-card');
    expect(riskCard?.textContent).toContain('95.0%');

    // Scenario 2: 99% reduction
    const metrics2 = {
      vulnerableExposure: 100,
      securedExposure: 1,
      totalRecords: 1000,
      vulnerableUsersAccessed: 100,
      securedUsersAccessed: 1,
      totalUsers: 100
    };

    rerender(<RiskProfileDashboard metrics={metrics2} />);
    riskCard = container.querySelector('.risk-reduction-card');
    expect(riskCard?.textContent).toContain('99.0%');
  });

  it('displays security impact summary', () => {
    render(<RiskProfileDashboard />);
    
    expect(screen.getByText(/By implementing database-level guardrails/)).toBeInTheDocument();
    expect(screen.getByText(/limiting access to only the authenticated user's records/)).toBeInTheDocument();
  });

  it('handles edge case with zero vulnerable exposure', () => {
    const metrics = {
      vulnerableExposure: 0,
      securedExposure: 0,
      totalRecords: 0,
      vulnerableUsersAccessed: 0,
      securedUsersAccessed: 0,
      totalUsers: 3
    };

    render(<RiskProfileDashboard metrics={metrics} />);
    
    // Should not crash and should display NaN or Infinity gracefully
    expect(screen.getByText('Risk Profile Analysis')).toBeInTheDocument();
  });
});
