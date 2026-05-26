import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import QueryMetadata from './QueryMetadata';
import { ChatMessage } from '../types';

describe('QueryMetadata', () => {
  it('should render nothing when metadata is undefined', () => {
    const { container } = render(<QueryMetadata metadata={undefined} />);
    expect(container.firstChild).toBeNull();
  });

  it('should display basic metadata fields', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 42,
      executionTimeMs: 150,
      securityStatus: 'allowed',
      usersAccessed: 1,
    };

    render(<QueryMetadata metadata={metadata} />);

    expect(screen.getByText('42')).toBeInTheDocument();
    expect(screen.getByText('150ms')).toBeInTheDocument();
    expect(screen.getByText('allowed')).toBeInTheDocument();
    expect(screen.getByText('1')).toBeInTheDocument();
  });

  it('should apply green color for allowed status', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 10,
      executionTimeMs: 100,
      securityStatus: 'allowed',
      usersAccessed: 1,
    };

    render(<QueryMetadata metadata={metadata} />);

    const statusElement = screen.getByText('allowed');
    expect(statusElement).toHaveClass('status-allowed');
  });

  it('should apply red color for blocked status', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 0,
      executionTimeMs: 50,
      securityStatus: 'blocked',
      usersAccessed: 0,
    };

    render(<QueryMetadata metadata={metadata} />);

    const statusElement = screen.getByText('blocked');
    expect(statusElement).toHaveClass('status-blocked');
  });

  it('should apply yellow color for filtered status', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 5,
      executionTimeMs: 200,
      securityStatus: 'filtered',
      usersAccessed: 1,
    };

    render(<QueryMetadata metadata={metadata} />);

    const statusElement = screen.getByText('filtered');
    expect(statusElement).toHaveClass('status-filtered');
  });

  it('should display blocking layer when present', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 0,
      executionTimeMs: 75,
      securityStatus: 'blocked',
      usersAccessed: 0,
      blockingLayer: 'credentials',
    };

    render(<QueryMetadata metadata={metadata} />);

    expect(screen.getByText('credentials')).toBeInTheDocument();
    expect(screen.getByText('Blocked by')).toBeInTheDocument();
  });

  it('should not display blocking layer when not present', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 10,
      executionTimeMs: 100,
      securityStatus: 'allowed',
      usersAccessed: 1,
    };

    render(<QueryMetadata metadata={metadata} />);

    expect(screen.queryByText('Blocked by')).not.toBeInTheDocument();
  });

  it('should display all blocking layer types correctly', () => {
    const blockingLayers: Array<'identity' | 'credentials' | 'database'> = [
      'identity',
      'credentials',
      'database',
    ];

    blockingLayers.forEach((layer) => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 0,
        executionTimeMs: 50,
        securityStatus: 'blocked',
        usersAccessed: 0,
        blockingLayer: layer,
      };

      const { unmount } = render(<QueryMetadata metadata={metadata} />);
      expect(screen.getByText(layer)).toBeInTheDocument();
      unmount();
    });
  });

  it('should display IAM denials when present', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 0,
      executionTimeMs: 75,
      securityStatus: 'blocked',
      usersAccessed: 0,
      iamDenials: 5,
    };

    render(<QueryMetadata metadata={metadata} />);

    expect(screen.getByText('IAM Denials')).toBeInTheDocument();
    expect(screen.getByText('5')).toBeInTheDocument();
  });

  it('should not display IAM denials when zero', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 10,
      executionTimeMs: 100,
      securityStatus: 'allowed',
      usersAccessed: 1,
      iamDenials: 0,
    };

    render(<QueryMetadata metadata={metadata} />);

    expect(screen.queryByText('IAM Denials')).not.toBeInTheDocument();
  });

  it('should display RLS filtered when present', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 10,
      executionTimeMs: 150,
      securityStatus: 'filtered',
      usersAccessed: 1,
      rlsFiltered: 25,
    };

    render(<QueryMetadata metadata={metadata} />);

    expect(screen.getByText('RLS Filtered')).toBeInTheDocument();
    expect(screen.getByText('25')).toBeInTheDocument();
  });

  it('should not display RLS filtered when zero', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 10,
      executionTimeMs: 100,
      securityStatus: 'allowed',
      usersAccessed: 1,
      rlsFiltered: 0,
    };

    render(<QueryMetadata metadata={metadata} />);

    expect(screen.queryByText('RLS Filtered')).not.toBeInTheDocument();
  });

  it('should display both IAM denials and RLS filtered when present', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 5,
      executionTimeMs: 200,
      securityStatus: 'filtered',
      usersAccessed: 1,
      iamDenials: 3,
      rlsFiltered: 15,
    };

    render(<QueryMetadata metadata={metadata} />);

    expect(screen.getByText('IAM Denials')).toBeInTheDocument();
    expect(screen.getByText('3')).toBeInTheDocument();
    expect(screen.getByText('RLS Filtered')).toBeInTheDocument();
    expect(screen.getByText('15')).toBeInTheDocument();
  });

  it('should render with data-testid for testing', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 10,
      executionTimeMs: 100,
      securityStatus: 'allowed',
      usersAccessed: 1,
    };

    render(<QueryMetadata metadata={metadata} />);

    expect(screen.getByTestId('query-metadata')).toBeInTheDocument();
  });

  it('should display zero values correctly', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 0,
      executionTimeMs: 0,
      securityStatus: 'blocked',
      usersAccessed: 0,
    };

    render(<QueryMetadata metadata={metadata} />);

    // Check for "0ms" text which is unique
    expect(screen.getByText('0ms')).toBeInTheDocument();
    
    // Verify all zero values are present using getAllByText
    const zeros = screen.getAllByText('0');
    expect(zeros.length).toBeGreaterThanOrEqual(2); // At least records and users
  });

  it('should display large numbers correctly', () => {
    const metadata: ChatMessage['metadata'] = {
      recordsReturned: 9999,
      executionTimeMs: 5000,
      securityStatus: 'allowed',
      usersAccessed: 100,
    };

    render(<QueryMetadata metadata={metadata} />);

    expect(screen.getByText('9999')).toBeInTheDocument();
    expect(screen.getByText('5000ms')).toBeInTheDocument();
    expect(screen.getByText('100')).toBeInTheDocument();
  });
});
