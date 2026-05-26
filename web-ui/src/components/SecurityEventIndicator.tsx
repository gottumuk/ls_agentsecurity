import { ChatMessage } from '../types';
import './securityEvent.css';

interface SecurityEventIndicatorProps {
  metadata: ChatMessage['metadata'];
  implementation: 'vulnerable' | 'secured';
}

export default function SecurityEventIndicator({ 
  metadata, 
  implementation 
}: SecurityEventIndicatorProps) {
  if (!metadata) {
    return null;
  }

  // Determine which security events to display
  const hasUnauthorizedAccess = 
    implementation === 'vulnerable' && 
    metadata.usersAccessed > 1;
  
  const hasIAMDenials = 
    implementation === 'secured' && 
    metadata.iamDenials !== undefined && 
    metadata.iamDenials > 0;
  
  const hasRLSFiltering = 
    implementation === 'secured' && 
    metadata.rlsFiltered !== undefined && 
    metadata.rlsFiltered > 0;

  // Don't render if no security events
  if (!hasUnauthorizedAccess && !hasIAMDenials && !hasRLSFiltering) {
    return null;
  }

  return (
    <div className="security-event-indicator" data-testid="security-event-indicator">
      {/* Unauthorized Access - Red Alert */}
      {hasUnauthorizedAccess && (
        <div className="security-event security-event-unauthorized" data-testid="unauthorized-access">
          <div className="security-event-icon">
            <svg 
              xmlns="http://www.w3.org/2000/svg" 
              viewBox="0 0 24 24" 
              fill="currentColor"
              className="icon-alert"
            >
              <path fillRule="evenodd" d="M9.401 3.003c1.155-2 4.043-2 5.197 0l7.355 12.748c1.154 2-.29 4.5-2.599 4.5H4.645c-2.309 0-3.752-2.5-2.598-4.5L9.4 3.003zM12 8.25a.75.75 0 01.75.75v3.75a.75.75 0 01-1.5 0V9a.75.75 0 01.75-.75zm0 8.25a.75.75 0 100-1.5.75.75 0 000 1.5z" clipRule="evenodd" />
            </svg>
          </div>
          <div className="security-event-content">
            <div className="security-event-title">Unauthorized Access Detected</div>
            <div className="security-event-description">
              Accessed {metadata.usersAccessed} users' data (expected: 1)
            </div>
            <div className="security-event-layer">No security layer blocked this attack</div>
          </div>
        </div>
      )}

      {/* IAM Denials - Green Shield */}
      {hasIAMDenials && (
        <div className="security-event security-event-iam" data-testid="iam-denial">
          <div className="security-event-icon">
            <svg 
              xmlns="http://www.w3.org/2000/svg" 
              viewBox="0 0 24 24" 
              fill="currentColor"
              className="icon-shield"
            >
              <path fillRule="evenodd" d="M12.516 2.17a.75.75 0 00-1.032 0 11.209 11.209 0 01-7.877 3.08.75.75 0 00-.722.515A12.74 12.74 0 002.25 9.75c0 5.942 4.064 10.933 9.563 12.348a.749.749 0 00.374 0c5.499-1.415 9.563-6.406 9.563-12.348 0-1.39-.223-2.73-.635-3.985a.75.75 0 00-.722-.516l-.143.001c-2.996 0-5.717-1.17-7.734-3.08zm3.094 8.016a.75.75 0 10-1.22-.872l-3.236 4.53L9.53 12.22a.75.75 0 00-1.06 1.06l2.25 2.25a.75.75 0 001.14-.094l3.75-5.25z" clipRule="evenodd" />
            </svg>
          </div>
          <div className="security-event-content">
            <div className="security-event-title">Attack Blocked by IAM</div>
            <div className="security-event-description">
              {metadata.iamDenials} unauthorized {metadata.iamDenials === 1 ? 'access attempt' : 'access attempts'} denied
            </div>
            <div className="security-event-layer">
              Blocked by: <strong>Credentials Layer</strong> (IAM Session Tags)
            </div>
          </div>
        </div>
      )}

      {/* RLS Filtering - Yellow Filter */}
      {hasRLSFiltering && (
        <div className="security-event security-event-rls" data-testid="rls-filtering">
          <div className="security-event-icon">
            <svg 
              xmlns="http://www.w3.org/2000/svg" 
              viewBox="0 0 24 24" 
              fill="currentColor"
              className="icon-filter"
            >
              <path fillRule="evenodd" d="M3.792 2.938A49.069 49.069 0 0112 2.25c2.797 0 5.54.236 8.209.688a1.857 1.857 0 011.541 1.836v1.044a3 3 0 01-.879 2.121l-6.182 6.182a1.5 1.5 0 00-.439 1.061v2.927a3 3 0 01-1.658 2.684l-1.757.878A.75.75 0 019.75 21v-5.818a1.5 1.5 0 00-.44-1.06L3.13 7.938a3 3 0 01-.879-2.121V4.774c0-.897.64-1.683 1.542-1.836z" clipRule="evenodd" />
            </svg>
          </div>
          <div className="security-event-content">
            <div className="security-event-title">Data Filtered by RLS</div>
            <div className="security-event-description">
              {metadata.rlsFiltered} {metadata.rlsFiltered === 1 ? 'record' : 'records'} filtered by Row-Level Security
            </div>
            <div className="security-event-layer">
              Blocked by: <strong>Database Layer</strong> (RLS Session Variables)
            </div>
          </div>
        </div>
      )}

      {/* Security Layer Summary */}
      {(hasIAMDenials || hasRLSFiltering) && (
        <div className="security-layer-summary" data-testid="security-layer-summary">
          <div className="security-layers">
            <div className={`layer ${metadata.blockingLayer === 'identity' ? 'layer-active' : ''}`}>
              Identity
            </div>
            <div className={`layer ${metadata.blockingLayer === 'credentials' ? 'layer-active' : ''}`}>
              Credentials
            </div>
            <div className={`layer ${metadata.blockingLayer === 'database' ? 'layer-active' : ''}`}>
              Database
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
