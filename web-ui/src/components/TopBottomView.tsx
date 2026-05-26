import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import QueryInput from './QueryInput';
import PersonaSwitcher from './PersonaSwitcher';
import DataTable from './DataTable';
import { RiskMetrics } from '../types';
import { WebSocketService, createWebSocketService } from '../services/websocket';
import './topBottom.css';

// Build timestamp: 2026-03-19T20:15:00Z

export default function TopBottomView() {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();
  
  // Separate data for vulnerable and secured panels
  const [vulnerableData, setVulnerableData] = useState<any[]>([]);
  const [securedData, setSecuredData] = useState<any[]>([]);
  const [vulnerableMetadata, setVulnerableMetadata] = useState<any>(null);
  const [securedMetadata, setSecuredMetadata] = useState<any>(null);
  
  // Risk metrics state
  const [, setRiskMetrics] = useState<RiskMetrics | null>(null);
  
  const [isConnected, setIsConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [wsService, setWsService] = useState<WebSocketService | null>(null);
  const [, setCurrentQuery] = useState<string>('');

  // Initialize WebSocket connection
  useEffect(() => {
    if (!user?.tokens.idToken) {
      return;
    }

    const wsUrl = import.meta.env.VITE_WEBSOCKET_URL || 'wss://your-api-gateway-url';
    
    const service = createWebSocketService({
      url: wsUrl,
      token: user.tokens.idToken,
      reconnect: true,
    });

    service.onStateChange((state) => {
      setIsConnected(state === 'connected');
    });

    service.onMessage((message) => {
      if (message.type === 'response') {
        const messageType = (message as any).messageType;
        const payload = message.payload;
        
        // Handle risk metrics
        if (messageType === 'metrics' && payload.vulnerableRecords !== undefined) {
          const metrics: RiskMetrics = {
            vulnerableExposure: 100,
            securedExposure: payload.securedUsersAccessed > 0 
              ? (payload.securedUsersAccessed / (payload.vulnerableUsersAccessed || 1)) * 100 
              : 0,
            totalRecords: payload.vulnerableRecords || 300,
            vulnerableUsersAccessed: payload.vulnerableUsersAccessed || 3,
            securedUsersAccessed: payload.securedUsersAccessed || 1,
            totalUsers: payload.vulnerableUsersAccessed || 3,
          };
          setRiskMetrics(metrics);
          return;
        }
        
        // Handle data responses
        if (messageType === 'vulnerable') {
          setVulnerableData(payload.records || []);
          setVulnerableMetadata({
            recordCount: payload.recordCount || 0,
            usersAccessed: payload.usersAccessed || 0,
            securityStatus: payload.securityStatus,
          });
        } else if (messageType === 'secured') {
          setSecuredData(payload.records || []);
          setSecuredMetadata({
            recordCount: payload.recordCount || 0,
            usersAccessed: payload.usersAccessed || 0,
            securityStatus: payload.securityStatus,
            iamDenials: payload.iamDenials || 0,
            rlsFiltered: payload.rlsFiltered || 0,
          });
        }
        
        setIsLoading(false);
      } else if (message.type === 'error') {
        console.error('WebSocket error:', message.payload);
        setIsLoading(false);
      }
    });

    service.onError((error) => {
      console.error('WebSocket error:', error);
      setIsLoading(false);
    });

    service.connect();
    setWsService(service);

    return () => {
      service.disconnect();
    };
  }, [user?.tokens.idToken]);

  const handleSignOut = async () => {
    if (wsService) {
      wsService.disconnect();
    }
    await signOut();
    navigate('/signin');
  };

  const handleSendMessage = (content: string) => {
    if (!wsService || !isConnected) {
      return;
    }

    setCurrentQuery(content);
    setIsLoading(true);
    setVulnerableData([]);
    setSecuredData([]);
    setVulnerableMetadata(null);
    setSecuredMetadata(null);

    try {
      wsService.sendQuery(content, 'both');
    } catch (error) {
      console.error('Failed to send message:', error);
      setIsLoading(false);
    }
  };

  return (
    <div className="top-bottom-container">
      {/* Compact Header */}
      <header className="compact-header">
        <h1>AI Agent Security Demo <span style={{fontSize: '0.7rem', color: '#888', fontWeight: 'normal'}}>v2.0</span></h1>
        <div className="header-controls">
          <PersonaSwitcher />
          <button onClick={handleSignOut} className="btn-signout">
            Sign Out
          </button>
        </div>
      </header>

      {/* Main Content Area */}
      <div className="main-content">
        {/* Query Input Bar */}
        <div className="query-bar">
          <QueryInput
            onSendQuery={handleSendMessage}
            isConnected={isConnected}
            isLoading={isLoading}
          />
        </div>

        {/* Results Grid */}
        <div className="results-grid">
          {/* Vulnerable Results */}
          <div className="result-panel vulnerable-panel">
            <div className="panel-header vulnerable-header">
              <div className="header-title">
                <span className="icon">⚠️</span>
                <h2>Vulnerable (God-mode)</h2>
              </div>
              {vulnerableMetadata && (
                <div className="header-stats">
                  <span className="stat">{vulnerableMetadata.recordCount} records</span>
                  <span className="stat danger">{vulnerableMetadata.usersAccessed} users</span>
                </div>
              )}
            </div>
            <div className="panel-body">
              <DataTable data={vulnerableData} isLoading={isLoading && !vulnerableData.length} />
            </div>
          </div>

          {/* Secured Results */}
          <div className="result-panel secured-panel">
            <div className="panel-header secured-header">
              <div className="header-title">
                <span className="icon">🔒</span>
                <h2>Secured (IAM + RLS)</h2>
              </div>
              {securedMetadata && (
                <div className="header-stats">
                  <span className="stat">{securedMetadata.recordCount} records</span>
                  <span className="stat success">{securedMetadata.usersAccessed} users</span>
                  {securedMetadata.iamDenials > 0 && (
                    <span className="stat info">{securedMetadata.iamDenials} IAM blocks</span>
                  )}
                </div>
              )}
            </div>
            <div className="panel-body">
              <DataTable data={securedData} isLoading={isLoading && !securedData.length} />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
