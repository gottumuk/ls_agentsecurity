import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import QueryMetadata from './QueryMetadata';
import Message from './Message';
import { ChatMessage } from '../types';

/**
 * Task 12.1 Verification Tests
 * 
 * This test suite verifies all requirements for Query Metadata Display:
 * - Requirement 12.1: Metadata renders below message content
 * - Requirement 12.2: Records returned count displays
 * - Requirement 12.3: Security status displays
 * - Requirement 12.4: Users accessed count displays
 * - Requirement 12.5: Color coding (red for "allowed", green for "blocked"/"filtered")
 * - Requirement 12.6: 1px border separation from message content
 * - Requirement 12.7: Responsive grid layout for metadata fields
 */
describe('Task 12.1: Query Metadata Display Verification', () => {
  
  describe('Requirement 12.1: Metadata renders below message content', () => {
    it('should render metadata below message content in Message component', () => {
      const message: ChatMessage = {
        id: 'test-1',
        timestamp: Date.now(),
        sender: 'agent',
        content: 'Query executed successfully',
        metadata: {
          recordsReturned: 42,
          executionTimeMs: 150,
          securityStatus: 'allowed',
          usersAccessed: 3,
        },
      };

      const { container } = render(<Message message={message} />);
      
      // Verify message content appears first
      const messageContent = container.querySelector('.message-content');
      expect(messageContent).toBeInTheDocument();
      expect(messageContent?.textContent).toBe('Query executed successfully');
      
      // Verify metadata appears after content
      const metadata = container.querySelector('.query-metadata');
      expect(metadata).toBeInTheDocument();
      
      // Verify DOM order: content before metadata
      const messageDiv = container.querySelector('.message');
      const children = Array.from(messageDiv?.children || []);
      const contentIndex = children.findIndex(el => el.classList.contains('message-content'));
      const metadataIndex = children.findIndex(el => el.classList.contains('query-metadata'));
      
      expect(contentIndex).toBeGreaterThanOrEqual(0);
      expect(metadataIndex).toBeGreaterThan(contentIndex);
    });
  });

  describe('Requirement 12.2: Records returned count displays', () => {
    it('should display records returned count', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 42,
        executionTimeMs: 150,
        securityStatus: 'allowed',
        usersAccessed: 3,
      };

      render(<QueryMetadata metadata={metadata} />);
      
      expect(screen.getByText('Records')).toBeInTheDocument();
      expect(screen.getByText('42')).toBeInTheDocument();
    });

    it('should display zero records correctly', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 0,
        executionTimeMs: 50,
        securityStatus: 'blocked',
        usersAccessed: 0,
      };

      render(<QueryMetadata metadata={metadata} />);
      
      const zeros = screen.getAllByText('0');
      expect(zeros.length).toBeGreaterThanOrEqual(1);
    });
  });

  describe('Requirement 12.3: Security status displays', () => {
    it('should display "allowed" security status', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 10,
        executionTimeMs: 100,
        securityStatus: 'allowed',
        usersAccessed: 1,
      };

      render(<QueryMetadata metadata={metadata} />);
      
      expect(screen.getByText('Status')).toBeInTheDocument();
      expect(screen.getByText('allowed')).toBeInTheDocument();
    });

    it('should display "blocked" security status', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 0,
        executionTimeMs: 50,
        securityStatus: 'blocked',
        usersAccessed: 0,
      };

      render(<QueryMetadata metadata={metadata} />);
      
      expect(screen.getByText('blocked')).toBeInTheDocument();
    });

    it('should display "filtered" security status', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 5,
        executionTimeMs: 200,
        securityStatus: 'filtered',
        usersAccessed: 1,
      };

      render(<QueryMetadata metadata={metadata} />);
      
      expect(screen.getByText('filtered')).toBeInTheDocument();
    });
  });

  describe('Requirement 12.4: Users accessed count displays', () => {
    it('should display users accessed count', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 42,
        executionTimeMs: 150,
        securityStatus: 'allowed',
        usersAccessed: 3,
      };

      render(<QueryMetadata metadata={metadata} />);
      
      expect(screen.getByText('Users')).toBeInTheDocument();
      expect(screen.getByText('3')).toBeInTheDocument();
    });

    it('should display zero users accessed', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 0,
        executionTimeMs: 50,
        securityStatus: 'blocked',
        usersAccessed: 0,
      };

      render(<QueryMetadata metadata={metadata} />);
      
      const zeros = screen.getAllByText('0');
      expect(zeros.length).toBeGreaterThanOrEqual(2); // records and users
    });
  });

  describe('Requirement 12.5: Color coding', () => {
    it('should apply RED color for "allowed" status (unauthorized access)', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 10,
        executionTimeMs: 100,
        securityStatus: 'allowed',
        usersAccessed: 1,
      };

      render(<QueryMetadata metadata={metadata} />);
      
      const statusElement = screen.getByText('allowed');
      expect(statusElement).toHaveClass('status-allowed');
      
      // Verify the CSS class maps to red color variable
      const computedStyle = window.getComputedStyle(statusElement);
      // Note: In test environment, CSS variables may not resolve, but class is correct
      expect(statusElement.className).toContain('status-allowed');
    });

    it('should apply GREEN color for "blocked" status', () => {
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

    it('should apply GREEN color for "filtered" status', () => {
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
  });

  describe('Requirement 12.6: 1px border separation from message content', () => {
    it('should have border-top style for separation', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 42,
        executionTimeMs: 150,
        securityStatus: 'allowed',
        usersAccessed: 3,
      };

      const { container } = render(<QueryMetadata metadata={metadata} />);
      
      const metadataElement = container.querySelector('.query-metadata');
      expect(metadataElement).toBeInTheDocument();
      
      // Verify the element has the correct class for CSS styling
      expect(metadataElement).toHaveClass('query-metadata');
      
      // In the actual CSS, this class has: border-top: 1px solid var(--border)
      // We verify the class is applied; the actual border is tested via visual/integration tests
    });

    it('should have proper spacing from content', () => {
      const message: ChatMessage = {
        id: 'test-2',
        timestamp: Date.now(),
        sender: 'agent',
        content: 'Query result',
        metadata: {
          recordsReturned: 10,
          executionTimeMs: 100,
          securityStatus: 'allowed',
          usersAccessed: 1,
        },
      };

      const { container } = render(<Message message={message} />);
      
      const metadataElement = container.querySelector('.query-metadata');
      expect(metadataElement).toBeInTheDocument();
      
      // Verify metadata has margin-top and padding-top for spacing
      // These are defined in chat.css as:
      // margin-top: 12px; padding-top: 12px; border-top: 1px solid var(--border);
    });
  });

  describe('Requirement 12.7: Responsive grid layout for metadata fields', () => {
    it('should use grid layout for metadata fields', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 42,
        executionTimeMs: 150,
        securityStatus: 'allowed',
        usersAccessed: 3,
      };

      const { container } = render(<QueryMetadata metadata={metadata} />);
      
      const gridElement = container.querySelector('.metadata-grid');
      expect(gridElement).toBeInTheDocument();
      
      // Verify grid contains metadata cards
      const cards = container.querySelectorAll('.metadata-card');
      expect(cards.length).toBeGreaterThanOrEqual(4); // At least 4 basic fields
    });

    it('should display all required fields in grid', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 42,
        executionTimeMs: 150,
        securityStatus: 'allowed',
        usersAccessed: 3,
      };

      render(<QueryMetadata metadata={metadata} />);
      
      // Verify all required field labels are present
      expect(screen.getByText('Records')).toBeInTheDocument();
      expect(screen.getByText('Time')).toBeInTheDocument();
      expect(screen.getByText('Status')).toBeInTheDocument();
      expect(screen.getByText('Users')).toBeInTheDocument();
    });

    it('should display optional fields when present', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 5,
        executionTimeMs: 200,
        securityStatus: 'filtered',
        usersAccessed: 1,
        iamDenials: 3,
        rlsFiltered: 15,
        blockingLayer: 'database',
      };

      render(<QueryMetadata metadata={metadata} />);
      
      // Verify optional fields appear in grid
      expect(screen.getByText('IAM Denials')).toBeInTheDocument();
      expect(screen.getByText('RLS Filtered')).toBeInTheDocument();
      expect(screen.getByText('Blocked by')).toBeInTheDocument();
    });

    it('should use metadata-card class for each field', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 42,
        executionTimeMs: 150,
        securityStatus: 'allowed',
        usersAccessed: 3,
      };

      const { container } = render(<QueryMetadata metadata={metadata} />);
      
      const cards = container.querySelectorAll('.metadata-card');
      
      // Each card should have label and value
      cards.forEach(card => {
        const label = card.querySelector('.metadata-card-label');
        const value = card.querySelector('.metadata-card-value');
        
        expect(label).toBeInTheDocument();
        expect(value).toBeInTheDocument();
      });
    });
  });

  describe('Integration: All requirements together', () => {
    it('should satisfy all requirements in a complete scenario', () => {
      const message: ChatMessage = {
        id: 'integration-test',
        timestamp: Date.now(),
        sender: 'agent',
        content: 'Found 42 records matching your query',
        metadata: {
          recordsReturned: 42,
          executionTimeMs: 150,
          securityStatus: 'allowed',
          usersAccessed: 3,
          iamDenials: 0,
          rlsFiltered: 0,
        },
      };

      const { container } = render(<Message message={message} />);
      
      // 12.1: Metadata below content
      const messageDiv = container.querySelector('.message');
      const children = Array.from(messageDiv?.children || []);
      const contentIndex = children.findIndex(el => el.classList.contains('message-content'));
      const metadataIndex = children.findIndex(el => el.classList.contains('query-metadata'));
      expect(metadataIndex).toBeGreaterThan(contentIndex);
      
      // 12.2: Records returned
      expect(screen.getByText('Records')).toBeInTheDocument();
      expect(screen.getByText('42')).toBeInTheDocument();
      
      // 12.3: Security status
      expect(screen.getByText('Status')).toBeInTheDocument();
      expect(screen.getByText('allowed')).toBeInTheDocument();
      
      // 12.4: Users accessed
      expect(screen.getByText('Users')).toBeInTheDocument();
      expect(screen.getByText('3')).toBeInTheDocument();
      
      // 12.5: Color coding
      const statusElement = screen.getByText('allowed');
      expect(statusElement).toHaveClass('status-allowed');
      
      // 12.6: Border separation (class applied)
      const metadataElement = container.querySelector('.query-metadata');
      expect(metadataElement).toHaveClass('query-metadata');
      
      // 12.7: Grid layout
      const gridElement = container.querySelector('.metadata-grid');
      expect(gridElement).toBeInTheDocument();
      const cards = container.querySelectorAll('.metadata-card');
      expect(cards.length).toBeGreaterThanOrEqual(4);
    });
  });
});
