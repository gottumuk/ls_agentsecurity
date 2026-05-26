import React from 'react';
import './riskProfile.css';

interface RiskMetrics {
  vulnerableExposure: number;
  securedExposure: number;
  totalRecords: number;
  vulnerableUsersAccessed: number;
  securedUsersAccessed: number;
  totalUsers: number;
}

interface RiskProfileDashboardProps {
  metrics?: RiskMetrics;
  userContext?: {
    username?: string;
    email?: string;
  };
}

export const RiskProfileDashboard: React.FC<RiskProfileDashboardProps> = ({ metrics, userContext }) => {
  // Default metrics for demonstration
  const defaultMetrics: RiskMetrics = {
    vulnerableExposure: 100,
    securedExposure: 5,
    totalRecords: 300,
    vulnerableUsersAccessed: 3,
    securedUsersAccessed: 1,
    totalUsers: 3
  };

  const data = metrics || defaultMetrics;
  
  // Calculate risk reduction percentage
  const riskReduction = ((data.vulnerableExposure - data.securedExposure) / data.vulnerableExposure) * 100;
  
  // Calculate actual exposure percentages
  const vulnerablePercentage = (data.vulnerableUsersAccessed / data.totalUsers) * 100;
  const securedPercentage = (data.securedUsersAccessed / data.totalUsers) * 100;
  
  // Calculate records accessible
  const vulnerableRecordsAccessible = data.totalRecords;
  const securedRecordsAccessible = Math.floor(data.totalRecords / data.totalUsers);

  // Export functionality
  const generateReportData = () => {
    return {
      timestamp: new Date().toISOString(),
      userContext: {
        username: userContext?.username || 'demo-user',
        email: userContext?.email || 'demo@example.com',
      },
      riskMetrics: {
        vulnerableSystem: {
          exposurePercentage: data.vulnerableExposure,
          usersAccessible: data.vulnerableUsersAccessed,
          totalUsers: data.totalUsers,
          recordsAtRisk: vulnerableRecordsAccessible,
          userAccessPercentage: vulnerablePercentage,
        },
        securedSystem: {
          exposurePercentage: data.securedExposure,
          usersAccessible: data.securedUsersAccessed,
          totalUsers: data.totalUsers,
          recordsAtRisk: securedRecordsAccessible,
          userAccessPercentage: securedPercentage,
        },
        riskReduction: {
          percentage: riskReduction,
          description: `Risk reduced from ${data.vulnerableExposure}% to <${data.securedExposure}%`,
        },
      },
      calculationDetails: {
        totalRecords: data.totalRecords,
        vulnerableRecordsAccessible,
        securedRecordsAccessible,
        recordsProtected: vulnerableRecordsAccessible - securedRecordsAccessible,
        protectionRate: ((vulnerableRecordsAccessible - securedRecordsAccessible) / vulnerableRecordsAccessible * 100).toFixed(2) + '%',
      },
      summary: `By implementing database-level guardrails, the secured system reduces unauthorized data exposure by ${riskReduction.toFixed(1)}%, limiting access to only the authenticated user's records. The vulnerable system exposes ${vulnerableRecordsAccessible} records from ${data.vulnerableUsersAccessed} users, while the secured system limits exposure to approximately ${securedRecordsAccessible} records from ${data.securedUsersAccessed} user.`,
    };
  };

  const exportAsJSON = () => {
    const reportData = generateReportData();
    const jsonString = JSON.stringify(reportData, null, 2);
    const blob = new Blob([jsonString], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `risk-assessment-report-${new Date().toISOString().split('T')[0]}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const exportAsPDF = () => {
    // PDF export is optional - for now, we'll create a simple text-based PDF alternative
    // In a production system, you would use a library like jsPDF or pdfmake
    alert('PDF export is not yet implemented. Please use JSON export for now.');
  };

  return (
    <div className="risk-profile-dashboard">
      <div className="dashboard-header">
        <h2 className="dashboard-title">Risk Profile Analysis</h2>
        <div className="export-buttons">
          <button 
            className="export-button export-json" 
            onClick={exportAsJSON}
            title="Export risk assessment report as JSON"
          >
            Export JSON
          </button>
          <button 
            className="export-button export-pdf" 
            onClick={exportAsPDF}
            title="Export risk assessment report as PDF (optional)"
          >
            Export PDF
          </button>
        </div>
      </div>
      
      {/* Risk Reduction Summary */}
      <div className="risk-summary">
        <div className="risk-reduction-card">
          <div className="risk-reduction-value">{riskReduction.toFixed(1)}%</div>
          <div className="risk-reduction-label">Risk Reduction</div>
          <div className="risk-reduction-subtitle">
            From {data.vulnerableExposure}% exposure to &lt;{data.securedExposure}% exposure
          </div>
        </div>
      </div>

      {/* Data Exposure Comparison - Bar Charts */}
      <div className="metrics-section">
        <h3 className="section-title">Data Exposure Comparison</h3>
        
        <div className="chart-container">
          <div className="chart-row">
            <div className="chart-label">Vulnerable System</div>
            <div className="bar-wrapper">
              <div 
                className="bar bar-vulnerable" 
                style={{ width: `${vulnerablePercentage}%` }}
              >
                <span className="bar-value">{vulnerablePercentage.toFixed(0)}%</span>
              </div>
            </div>
            <div className="chart-stats">
              {data.vulnerableUsersAccessed} of {data.totalUsers} users accessible
            </div>
          </div>

          <div className="chart-row">
            <div className="chart-label">Secured System</div>
            <div className="bar-wrapper">
              <div 
                className="bar bar-secured" 
                style={{ width: `${securedPercentage}%` }}
              >
                <span className="bar-value">{securedPercentage.toFixed(0)}%</span>
              </div>
            </div>
            <div className="chart-stats">
              {data.securedUsersAccessed} of {data.totalUsers} users accessible
            </div>
          </div>
        </div>
      </div>

      {/* Pie Charts for Visual Impact */}
      <div className="metrics-section">
        <h3 className="section-title">User Access Distribution</h3>
        
        <div className="pie-charts-container">
          <div className="pie-chart-wrapper">
            <div className="pie-chart-title">Vulnerable System</div>
            <div className="pie-chart">
              <svg viewBox="0 0 200 200" className="pie-svg">
                {/* Full circle for 100% exposure */}
                <circle
                  cx="100"
                  cy="100"
                  r="80"
                  fill="none"
                  stroke="#ef4444"
                  strokeWidth="40"
                  strokeDasharray="502.65 502.65"
                  transform="rotate(-90 100 100)"
                />
                <text x="100" y="100" textAnchor="middle" dy="0.3em" className="pie-chart-text">
                  100%
                </text>
                <text x="100" y="130" textAnchor="middle" className="pie-chart-subtext">
                  Exposed
                </text>
              </svg>
            </div>
            <div className="pie-chart-legend">
              <div className="legend-item">
                <span className="legend-color vulnerable-color"></span>
                <span className="legend-text">{data.vulnerableUsersAccessed} users accessible</span>
              </div>
              <div className="legend-item">
                <span className="legend-text-detail">{vulnerableRecordsAccessible} records at risk</span>
              </div>
            </div>
          </div>

          <div className="pie-chart-wrapper">
            <div className="pie-chart-title">Secured System</div>
            <div className="pie-chart">
              <svg viewBox="0 0 200 200" className="pie-svg">
                {/* Small slice for secured exposure */}
                <circle
                  cx="100"
                  cy="100"
                  r="80"
                  fill="none"
                  stroke="#e5e7eb"
                  strokeWidth="40"
                />
                <circle
                  cx="100"
                  cy="100"
                  r="80"
                  fill="none"
                  stroke="#10b981"
                  strokeWidth="40"
                  strokeDasharray={`${(securedPercentage / 100) * 502.65} 502.65`}
                  transform="rotate(-90 100 100)"
                />
                <text x="100" y="100" textAnchor="middle" dy="0.3em" className="pie-chart-text">
                  &lt;{data.securedExposure}%
                </text>
                <text x="100" y="130" textAnchor="middle" className="pie-chart-subtext">
                  Exposed
                </text>
              </svg>
            </div>
            <div className="pie-chart-legend">
              <div className="legend-item">
                <span className="legend-color secured-color"></span>
                <span className="legend-text">{data.securedUsersAccessed} user accessible</span>
              </div>
              <div className="legend-item">
                <span className="legend-text-detail">~{securedRecordsAccessible} records at risk</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Detailed Metrics */}
      <div className="metrics-section">
        <h3 className="section-title">Detailed Metrics</h3>
        
        <div className="metrics-grid">
          <div className="metric-card metric-vulnerable">
            <div className="metric-title">Vulnerable System</div>
            <div className="metric-details">
              <div className="metric-row">
                <span className="metric-label">Exposure:</span>
                <span className="metric-value">{data.vulnerableExposure}%</span>
              </div>
              <div className="metric-row">
                <span className="metric-label">Users Accessible:</span>
                <span className="metric-value">{data.vulnerableUsersAccessed} / {data.totalUsers}</span>
              </div>
              <div className="metric-row">
                <span className="metric-label">Records at Risk:</span>
                <span className="metric-value">{vulnerableRecordsAccessible}</span>
              </div>
            </div>
          </div>

          <div className="metric-card metric-secured">
            <div className="metric-title">Secured System</div>
            <div className="metric-details">
              <div className="metric-row">
                <span className="metric-label">Exposure:</span>
                <span className="metric-value">&lt;{data.securedExposure}%</span>
              </div>
              <div className="metric-row">
                <span className="metric-label">Users Accessible:</span>
                <span className="metric-value">{data.securedUsersAccessed} / {data.totalUsers}</span>
              </div>
              <div className="metric-row">
                <span className="metric-label">Records at Risk:</span>
                <span className="metric-value">~{securedRecordsAccessible}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Security Impact */}
      <div className="metrics-section">
        <h3 className="section-title">Security Impact</h3>
        <div className="impact-summary">
          <p className="impact-text">
            By implementing database-level guardrails, the secured system reduces 
            unauthorized data exposure by <strong>{riskReduction.toFixed(1)}%</strong>, 
            limiting access to only the authenticated user's records. The vulnerable system 
            exposes <strong>{vulnerableRecordsAccessible} records from {data.vulnerableUsersAccessed} users</strong>, 
            while the secured system limits exposure to approximately <strong>{securedRecordsAccessible} records 
            from {data.securedUsersAccessed} user</strong>.
          </p>
        </div>
      </div>
    </div>
  );
};

export default RiskProfileDashboard;
