import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import SecurityEventIndicator from './SecurityEventIndicator';
import { ChatMessage } from '../types';

describe('SecurityEventIndicator', () => {
  describe('Unauthorized Access (Vulnerable System)', () => {
    it('should display red alert for unauthorized access in vulnerable system', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 100,
        executionTimeMs: 250,
        securityStatus: 'blocked',
        usersAccessed: 5, // Multiple users accessed
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="vulnerable" 
        />
      );

      const unauthorizedEvent = screen.getByTestId('unauthorized-access');
      expect(unauthorizedEvent).toBeInTheDocument();
      expect(unauthorizedEvent).toHaveClass('security-event-unauthorized');
      expect(screen.getByText('Unauthorized Access Detected')).toBeInTheDocument();
      expect(screen.getByText(/Accessed 5 users' data/)).toBeInTheDocument();
      expect(screen.getByText(/No security layer blocked this attack/)).toBeInTheDocument();
    });

    it('should not display unauthorized access when only 1 user accessed', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 50,
        executionTimeMs: 150,
        securityStatus: 'allowed',
        usersAccessed: 1, // Only one user
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="vulnerable" 
        />
      );

      expect(screen.queryByTestId('unauthorized-access')).not.toBeInTheDocument();
    });

    it('should handle singular user correctly in message', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 100,
        executionTimeMs: 250,
        securityStatus: 'blocked',
        usersAccessed: 2,
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="vulnerable" 
        />
      );

      expect(screen.getByText(/Accessed 2 users' data/)).toBeInTheDocument();
    });
  });

  describe('IAM Denials (Secured System)', () => {
    it('should display green shield for IAM denials', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 0,
        executionTimeMs: 100,
        securityStatus: 'blocked',
        usersAccessed: 1,
        iamDenials: 3,
        blockingLayer: 'credentials',
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="secured" 
        />
      );

      const iamEvent = screen.getByTestId('iam-denial');
      expect(iamEvent).toBeInTheDocument();
      expect(iamEvent).toHaveClass('security-event-iam');
      expect(screen.getByText('Attack Blocked by IAM')).toBeInTheDocument();
      expect(screen.getByText(/3 unauthorized access attempts denied/)).toBeInTheDocument();
      expect(screen.getByText(/Credentials Layer/)).toBeInTheDocument();
      expect(screen.getByText(/IAM Session Tags/)).toBeInTheDocument();
    });

    it('should handle singular IAM denial correctly', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 0,
        executionTimeMs: 100,
        securityStatus: 'blocked',
        usersAccessed: 1,
        iamDenials: 1,
        blockingLayer: 'credentials',
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="secured" 
        />
      );

      expect(screen.getByText(/1 unauthorized access attempt denied/)).toBeInTheDocument();
    });

    it('should not display IAM denials when count is 0', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 50,
        executionTimeMs: 150,
        securityStatus: 'allowed',
        usersAccessed: 1,
        iamDenials: 0,
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="secured" 
        />
      );

      expect(screen.queryByTestId('iam-denial')).not.toBeInTheDocument();
    });

    it('should not display IAM denials in vulnerable implementation', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 0,
        executionTimeMs: 100,
        securityStatus: 'blocked',
        usersAccessed: 1,
        iamDenials: 3,
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="vulnerable" 
        />
      );

      expect(screen.queryByTestId('iam-denial')).not.toBeInTheDocument();
    });
  });

  describe('RLS Filtering (Secured System)', () => {
    it('should display yellow filter for RLS filtering', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 50,
        executionTimeMs: 200,
        securityStatus: 'filtered',
        usersAccessed: 1,
        rlsFiltered: 150,
        blockingLayer: 'database',
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="secured" 
        />
      );

      const rlsEvent = screen.getByTestId('rls-filtering');
      expect(rlsEvent).toBeInTheDocument();
      expect(rlsEvent).toHaveClass('security-event-rls');
      expect(screen.getByText('Data Filtered by RLS')).toBeInTheDocument();
      expect(screen.getByText(/150 records filtered/)).toBeInTheDocument();
      expect(screen.getByText(/Database Layer/)).toBeInTheDocument();
      expect(screen.getByText(/RLS Session Variables/)).toBeInTheDocument();
    });

    it('should handle singular RLS filtered record correctly', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 50,
        executionTimeMs: 200,
        securityStatus: 'filtered',
        usersAccessed: 1,
        rlsFiltered: 1,
        blockingLayer: 'database',
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="secured" 
        />
      );

      expect(screen.getByText(/1 record filtered/)).toBeInTheDocument();
    });

    it('should not display RLS filtering when count is 0', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 50,
        executionTimeMs: 150,
        securityStatus: 'allowed',
        usersAccessed: 1,
        rlsFiltered: 0,
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="secured" 
        />
      );

      expect(screen.queryByTestId('rls-filtering')).not.toBeInTheDocument();
    });

    it('should not display RLS filtering in vulnerable implementation', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 50,
        executionTimeMs: 200,
        securityStatus: 'filtered',
        usersAccessed: 1,
        rlsFiltered: 150,
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="vulnerable" 
        />
      );

      expect(screen.queryByTestId('rls-filtering')).not.toBeInTheDocument();
    });
  });

  describe('Security Layer Summary', () => {
    it('should display security layer summary when IAM denials present', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 0,
        executionTimeMs: 100,
        securityStatus: 'blocked',
        usersAccessed: 1,
        iamDenials: 3,
        blockingLayer: 'credentials',
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="secured" 
        />
      );

      const summary = screen.getByTestId('security-layer-summary');
      expect(summary).toBeInTheDocument();
      expect(screen.getByText('Identity')).toBeInTheDocument();
      expect(screen.getByText('Credentials')).toBeInTheDocument();
      expect(screen.getByText('Database')).toBeInTheDocument();
    });

    it('should display security layer summary when RLS filtering present', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 50,
        executionTimeMs: 200,
        securityStatus: 'filtered',
        usersAccessed: 1,
        rlsFiltered: 150,
        blockingLayer: 'database',
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="secured" 
        />
      );

      const summary = screen.getByTestId('security-layer-summary');
      expect(summary).toBeInTheDocument();
    });

    it('should highlight active blocking layer', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 0,
        executionTimeMs: 100,
        securityStatus: 'blocked',
        usersAccessed: 1,
        iamDenials: 3,
        blockingLayer: 'credentials',
      };

      const { container } = render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="secured" 
        />
      );

      const credentialsLayer = container.querySelector('.layer.layer-active');
      expect(credentialsLayer).toBeInTheDocument();
      expect(credentialsLayer?.textContent).toBe('Credentials');
    });

    it('should not display security layer summary for vulnerable system', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 100,
        executionTimeMs: 250,
        securityStatus: 'blocked',
        usersAccessed: 5,
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="vulnerable" 
        />
      );

      expect(screen.queryByTestId('security-layer-summary')).not.toBeInTheDocument();
    });
  });

  describe('Multiple Security Events', () => {
    it('should display both IAM denials and RLS filtering together', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 50,
        executionTimeMs: 200,
        securityStatus: 'filtered',
        usersAccessed: 1,
        iamDenials: 2,
        rlsFiltered: 100,
        blockingLayer: 'database',
      };

      render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="secured" 
        />
      );

      expect(screen.getByTestId('iam-denial')).toBeInTheDocument();
      expect(screen.getByTestId('rls-filtering')).toBeInTheDocument();
      expect(screen.getByTestId('security-layer-summary')).toBeInTheDocument();
    });
  });

  describe('Edge Cases', () => {
    it('should return null when metadata is undefined', () => {
      const { container } = render(
        <SecurityEventIndicator 
          metadata={undefined} 
          implementation="secured" 
        />
      );

      expect(container.firstChild).toBeNull();
    });

    it('should return null when no security events to display', () => {
      const metadata: ChatMessage['metadata'] = {
        recordsReturned: 50,
        executionTimeMs: 150,
        securityStatus: 'allowed',
        usersAccessed: 1,
      };

      const { container } = render(
        <SecurityEventIndicator 
          metadata={metadata} 
          implementation="secured" 
        />
      );

      expect(container.firstChild).toBeNull();
    });

    it('should handle all blocking layers correctly', () => {
      const layers: Array<'identity' | 'credentials' | 'database'> = [
        'identity',
        'credentials',
        'database',
      ];

      layers.forEach((layer) => {
        const metadata: ChatMessage['metadata'] = {
          recordsReturned: 0,
          executionTimeMs: 100,
          securityStatus: 'blocked',
          usersAccessed: 1,
          iamDenials: 1,
          blockingLayer: layer,
        };

        const { container } = render(
          <SecurityEventIndicator 
            metadata={metadata} 
            implementation="secured" 
          />
        );

        const activeLayer = container.querySelector('.layer.layer-active');
        expect(activeLayer?.textContent?.toLowerCase()).toBe(layer);
      });
    });
  });
});
