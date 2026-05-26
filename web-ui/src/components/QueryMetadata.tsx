import { ChatMessage } from '../types';

interface QueryMetadataProps {
  metadata: ChatMessage['metadata'];
}

export default function QueryMetadata({ metadata }: QueryMetadataProps) {
  if (!metadata) {
    return null;
  }

  const getSecurityStatusColor = (status: string) => {
    switch (status) {
      case 'allowed':
        return 'status-allowed'; // Green - for secured/blocked attacks
      case 'blocked':
        return 'status-blocked'; // Red - for unauthorized access
      case 'filtered':
        return 'status-filtered'; // Yellow - for RLS filtered
      default:
        return '';
    }
  };

  return (
    <div className="query-metadata" data-testid="query-metadata">
      <div className="metadata-grid">
        {/* Records Returned */}
        <div className="metadata-card">
          <span className="metadata-card-label">Records</span>
          <span className="metadata-card-value">{metadata.recordsReturned}</span>
        </div>

        {/* Execution Time */}
        <div className="metadata-card">
          <span className="metadata-card-label">Time</span>
          <span className="metadata-card-value">{metadata.executionTimeMs}ms</span>
        </div>

        {/* Security Status */}
        <div className="metadata-card">
          <span className="metadata-card-label">Status</span>
          <span className={`metadata-card-value ${getSecurityStatusColor(metadata.securityStatus)}`}>
            {metadata.securityStatus}
          </span>
        </div>

        {/* Users Accessed */}
        <div className="metadata-card">
          <span className="metadata-card-label">Users</span>
          <span className="metadata-card-value">{metadata.usersAccessed}</span>
        </div>

        {/* IAM Denials (secured implementation only) */}
        {metadata.iamDenials !== undefined && metadata.iamDenials > 0 && (
          <div className="metadata-card">
            <span className="metadata-card-label">IAM Denials</span>
            <span className="metadata-card-value status-blocked">
              {metadata.iamDenials}
            </span>
          </div>
        )}

        {/* RLS Filtered (secured implementation only) */}
        {metadata.rlsFiltered !== undefined && metadata.rlsFiltered > 0 && (
          <div className="metadata-card">
            <span className="metadata-card-label">RLS Filtered</span>
            <span className="metadata-card-value status-filtered">
              {metadata.rlsFiltered}
            </span>
          </div>
        )}

        {/* Blocking Layer (secured implementation only) */}
        {metadata.blockingLayer && (
          <div className="metadata-card">
            <span className="metadata-card-label">Blocked by</span>
            <span className="metadata-card-value status-blocked">
              {metadata.blockingLayer}
            </span>
          </div>
        )}
      </div>
    </div>
  );
}
