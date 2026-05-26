import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import React from 'react';
import { RiskProfileDashboard } from './RiskProfileDashboard';

describe('RiskProfileDashboard Export Functionality', () => {
  let createObjectURLSpy: ReturnType<typeof vi.spyOn>;
  let revokeObjectURLSpy: ReturnType<typeof vi.spyOn>;
  let alertSpy: ReturnType<typeof vi.spyOn>;
  let mockLink: HTMLAnchorElement;

  beforeEach(() => {
    // Mock URL methods first (these don't interfere with rendering)
    createObjectURLSpy = vi.spyOn(URL, 'createObjectURL').mockReturnValue('blob:mock-url');
    revokeObjectURLSpy = vi.spyOn(URL, 'revokeObjectURL').mockImplementation(() => {});
    alertSpy = vi.spyOn(window, 'alert').mockImplementation(() => {});
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });
  
  const setupDownloadMocks = () => {
    // Store original createElement
    const originalCreateElement = document.createElement.bind(document);
    
    // Create a real anchor element for mocking
    mockLink = originalCreateElement('a');
    mockLink.click = vi.fn();
    
    // Mock document.createElement to return our mock link only for 'a' tags
    vi.spyOn(document, 'createElement').mockImplementation(((tagName: string) => {
      if (tagName === 'a') {
        return mockLink;
      }
      return originalCreateElement(tagName);
    }) as any);
    
    // Mock appendChild and removeChild
    vi.spyOn(document.body, 'appendChild').mockImplementation((node) => node);
    vi.spyOn(document.body, 'removeChild').mockImplementation((node) => node);
  };

  it('renders export buttons', () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 5,
      totalRecords: 300,
      vulnerableUsersAccessed: 3,
      securedUsersAccessed: 1,
      totalUsers: 3,
    };

    const { getByText } = render(<RiskProfileDashboard metrics={metrics} />);
    
    expect(getByText('Export JSON')).toBeInTheDocument();
    expect(getByText('Export PDF')).toBeInTheDocument();
  });

  it('exports JSON report with correct structure when clicked', async () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 5,
      totalRecords: 300,
      vulnerableUsersAccessed: 3,
      securedUsersAccessed: 1,
      totalUsers: 3,
    };

    const userContext = {
      username: 'testuser',
      email: 'test@example.com',
    };

    const { getByText } = render(<RiskProfileDashboard metrics={metrics} userContext={userContext} />);
    
    // Setup mocks after render but before click
    setupDownloadMocks();
    
    const exportButton = getByText('Export JSON');
    fireEvent.click(exportButton);

    // Verify Blob was created
    expect(createObjectURLSpy).toHaveBeenCalled();
    
    // Get the Blob that was created
    const blobCall = createObjectURLSpy.mock.calls[0];
    const blob = blobCall[0] as Blob;
    
    // Verify blob type
    expect(blob.type).toBe('application/json');
    
    // Read blob content using FileReader
    const text = await new Promise<string>((resolve) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result as string);
      reader.readAsText(blob);
    });
    
    const reportData = JSON.parse(text);
    
    // Verify report structure
    expect(reportData).toHaveProperty('timestamp');
    expect(reportData).toHaveProperty('userContext');
    expect(reportData).toHaveProperty('riskMetrics');
    expect(reportData).toHaveProperty('calculationDetails');
    expect(reportData).toHaveProperty('summary');
    
    // Verify user context
    expect(reportData.userContext.username).toBe('testuser');
    expect(reportData.userContext.email).toBe('test@example.com');
    
    // Verify risk metrics
    expect(reportData.riskMetrics.vulnerableSystem.exposurePercentage).toBe(100);
    expect(reportData.riskMetrics.securedSystem.exposurePercentage).toBe(5);
    expect(reportData.riskMetrics.riskReduction.percentage).toBe(95);
    
    // Verify calculation details
    expect(reportData.calculationDetails.totalRecords).toBe(300);
    expect(reportData.calculationDetails.vulnerableRecordsAccessible).toBe(300);
    expect(reportData.calculationDetails.securedRecordsAccessible).toBe(100);
    
    // Verify URL was revoked
    expect(revokeObjectURLSpy).toHaveBeenCalledWith('blob:mock-url');
  });

  it('uses default user context when not provided', async () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 5,
      totalRecords: 300,
      vulnerableUsersAccessed: 3,
      securedUsersAccessed: 1,
      totalUsers: 3,
    };

    const { getByText } = render(<RiskProfileDashboard metrics={metrics} />);
    
    // Setup mocks after render but before click
    setupDownloadMocks();
    
    const exportButton = getByText('Export JSON');
    fireEvent.click(exportButton);

    const blobCall = createObjectURLSpy.mock.calls[0];
    const blob = blobCall[0] as Blob;
    
    const text = await new Promise<string>((resolve) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result as string);
      reader.readAsText(blob);
    });
    
    const reportData = JSON.parse(text);
    
    expect(reportData.userContext.username).toBe('demo-user');
    expect(reportData.userContext.email).toBe('demo@example.com');
  });

  it('includes timestamp in ISO format', async () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 5,
      totalRecords: 300,
      vulnerableUsersAccessed: 3,
      securedUsersAccessed: 1,
      totalUsers: 3,
    };

    const { getByText } = render(<RiskProfileDashboard metrics={metrics} />);
    
    // Setup mocks after render but before click
    setupDownloadMocks();
    
    const exportButton = getByText('Export JSON');
    fireEvent.click(exportButton);

    const blobCall = createObjectURLSpy.mock.calls[0];
    const blob = blobCall[0] as Blob;
    
    const text = await new Promise<string>((resolve) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result as string);
      reader.readAsText(blob);
    });
    
    const reportData = JSON.parse(text);
    
    // Verify timestamp is valid ISO string
    expect(() => new Date(reportData.timestamp)).not.toThrow();
    expect(reportData.timestamp).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}/);
  });

  it('calculates protection rate correctly', async () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 2,
      totalRecords: 500,
      vulnerableUsersAccessed: 5,
      securedUsersAccessed: 1,
      totalUsers: 5,
    };

    const { getByText } = render(<RiskProfileDashboard metrics={metrics} />);
    
    // Setup mocks after render but before click
    setupDownloadMocks();
    
    const exportButton = getByText('Export JSON');
    fireEvent.click(exportButton);

    const blobCall = createObjectURLSpy.mock.calls[0];
    const blob = blobCall[0] as Blob;
    
    const text = await new Promise<string>((resolve) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result as string);
      reader.readAsText(blob);
    });
    
    const reportData = JSON.parse(text);
    
    // Vulnerable: 500 records, Secured: 100 records (500/5)
    // Protection rate: (500 - 100) / 500 * 100 = 80%
    expect(reportData.calculationDetails.protectionRate).toBe('80.00%');
  });

  it('shows alert for PDF export (not implemented)', () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 5,
      totalRecords: 300,
      vulnerableUsersAccessed: 3,
      securedUsersAccessed: 1,
      totalUsers: 3,
    };

    const { getByText } = render(<RiskProfileDashboard metrics={metrics} />);
    
    // Setup mocks after render but before click
    setupDownloadMocks();
    
    const pdfButton = getByText('Export PDF');
    fireEvent.click(pdfButton);

    expect(alertSpy).toHaveBeenCalledWith(
      'PDF export is not yet implemented. Please use JSON export for now.'
    );
  });

  it('creates download link with correct filename', () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 5,
      totalRecords: 300,
      vulnerableUsersAccessed: 3,
      securedUsersAccessed: 1,
      totalUsers: 3,
    };

    const { getByText } = render(<RiskProfileDashboard metrics={metrics} />);
    
    // Setup mocks after render but before click
    setupDownloadMocks();
    
    const exportButton = getByText('Export JSON');
    fireEvent.click(exportButton);
    
    // Verify filename includes date
    expect(mockLink.download).toMatch(/^risk-assessment-report-\d{4}-\d{2}-\d{2}\.json$/);
  });

  it('includes summary text in report', async () => {
    const metrics = {
      vulnerableExposure: 100,
      securedExposure: 5,
      totalRecords: 300,
      vulnerableUsersAccessed: 3,
      securedUsersAccessed: 1,
      totalUsers: 3,
    };

    const { getByText } = render(<RiskProfileDashboard metrics={metrics} />);
    
    // Setup mocks after render but before click
    setupDownloadMocks();
    
    const exportButton = getByText('Export JSON');
    fireEvent.click(exportButton);

    const blobCall = createObjectURLSpy.mock.calls[0];
    const blob = blobCall[0] as Blob;
    
    const text = await new Promise<string>((resolve) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result as string);
      reader.readAsText(blob);
    });
    
    const reportData = JSON.parse(text);
    
    expect(reportData.summary).toContain('database-level guardrails');
    expect(reportData.summary).toContain('95.0%');
    expect(reportData.summary).toContain('300 records');
  });
});
