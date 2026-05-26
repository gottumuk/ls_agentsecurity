import { useState, useEffect, useRef } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import ChatPanel from './ChatPanel';
import RiskProfileDashboard from './RiskProfileDashboard';
import AttackLibrary from './AttackLibrary';
import PersonaSwitcher from './PersonaSwitcher';
import PanelLabel from './PanelLabel';
import { ChatMessage, RiskMetrics } from '../types';
import { WebSocketService, createWebSocketService } from '../services/websocket';
import './sideBySide.css';

export default function SideBySideView() {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();
  
  // Separate message arrays for vulnerable and secured panels
  const [vulnerableMessages, setVulnerableMessages] = useState<ChatMessage[]>([]);
  const [securedMessages, setSecuredMessages] = useState<ChatMessage[]>([]);
  
  // Risk metrics state
  const [riskMetrics, setRiskMetrics] = useState<RiskMetrics | null>(null);
  
  const [isConnected, setIsConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [wsService, setWsService] = useState<WebSocketService | null>(null);
  
  // Tab state for cleaner layout
  const [activeTab, setActiveTab] = useState<'chat' | 'attacks' | 'risk'>('chat');
  
  // Track last error timestamp for deduplication
  const lastErrorTimeRef = useRef<number>(0);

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

    // Handle connection state changes
    service.onStateChange((state) => {
      setIsConnected(state === 'connected');
    });

    // Handle incoming messages
    service.onMessage((message) => {
      if (message.type === 'response') {
        // Lambda sends messageType at top level, not in payload
        const messageType = (message as any).messageType;
        const payload = message.payload;
        
        // Handle risk metrics message (messageType === 'metrics')
        if (messageType === 'metrics' && payload.vulnerableRecords !== undefined && payload.securedRecords !== undefined) {
          const metrics: RiskMetrics = {
            vulnerableExposure: 100, // Vulnerable system has 100% exposure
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
        
        // Format the response content based on the payload structure
        let content = 'No response';
        let records: any[] | undefined = undefined;
        
        if (payload.records && Array.isArray(payload.records)) {
          // Format database query results
          const recordCount = payload.recordCount || payload.records.length;
          const usersAccessed = payload.usersAccessed || 0;
          const truncated = payload.recordsTruncated || false;
          
          content = `Found ${recordCount} record${recordCount !== 1 ? 's' : ''} (${usersAccessed} user${usersAccessed !== 1 ? 's' : ''} accessed)`;
          
          if (truncated) {
            content += `\n\nShowing first ${payload.records.length} records (truncated for display)`;
          }
          
          // Pass records separately for table rendering
          records = payload.records;
        } else if (payload.content) {
          content = payload.content;
        } else if (payload.response) {
          content = payload.response;
        }
        
        const chatMessage: ChatMessage = {
          id: crypto.randomUUID(),
          timestamp: Date.now(),
          sender: 'agent',
          content,
          records, // Add records field for table rendering
          metadata: {
            recordsReturned: payload.recordCount || 0,
            executionTimeMs: 0, // Not provided by Lambda yet
            securityStatus: payload.securityStatus === 'protected' ? 'filtered' : 
                          payload.securityStatus === 'unprotected' ? 'allowed' : 'blocked',
            usersAccessed: payload.usersAccessed || 0,
            iamDenials: payload.iamDenials,
            rlsFiltered: payload.rlsFiltered,
          },
        };

        // Route message to appropriate panel based on messageType
        if (messageType === 'vulnerable') {
          setVulnerableMessages((prev) => [...prev, chatMessage]);
        } else if (messageType === 'secured') {
          setSecuredMessages((prev) => [...prev, chatMessage]);
        } else {
          // If messageType is missing or 'both', add to both panels
          setVulnerableMessages((prev) => [...prev, chatMessage]);
          setSecuredMessages((prev) => [...prev, chatMessage]);
        }
        
        setIsLoading(false);
      } else if (message.type === 'error') {
        const errorMessage: ChatMessage = {
          id: crypto.randomUUID(),
          timestamp: Date.now(),
          sender: 'agent',
          content: `Error: ${message.payload.error || 'Unknown error'}`,
        };
        
        // Add error to both panels
        setVulnerableMessages((prev) => [...prev, errorMessage]);
        setSecuredMessages((prev) => [...prev, errorMessage]);
        setIsLoading(false);
      }
    });

    // Handle errors
    service.onError((error) => {
      console.error('WebSocket error:', error);
      // Prevent error message spam - only show one error per 5 seconds
      const now = Date.now();
      
      // Check if last error was within 5 seconds
      if (now - lastErrorTimeRef.current < 5000) {
        return; // Skip duplicate error
      }
      
      lastErrorTimeRef.current = now;
      const errorMessage: ChatMessage = {
        id: crypto.randomUUID(),
        timestamp: now,
        sender: 'agent',
        content: `Connection error: ${error.message}. Reconnecting...`,
      };
      setVulnerableMessages((prev) => [...prev, errorMessage]);
      setSecuredMessages((prev) => [...prev, errorMessage]);
      setIsLoading(false);
    });

    // Connect to WebSocket
    service.connect();
    setWsService(service);

    // Cleanup on unmount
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
    if (!wsService) {
      console.warn('WebSocket service not initialized');
      return;
    }
    
    if (!isConnected) {
      const errorMsg: ChatMessage = {
        id: crypto.randomUUID(),
        timestamp: Date.now(),
        sender: 'agent',
        content: 'Not connected to server. Please wait for connection...',
      };
      setVulnerableMessages((prev) => [...prev, errorMsg]);
      setSecuredMessages((prev) => [...prev, errorMsg]);
      return;
    }

    // Add user message to both chat panels
    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      timestamp: Date.now(),
      sender: 'user',
      content,
    };
    
    setVulnerableMessages((prev) => [...prev, userMessage]);
    setSecuredMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    // Send query to both implementations
    try {
      wsService.sendQuery(content, 'both');
    } catch (error) {
      console.error('Failed to send message:', error);
      const errorMsg: ChatMessage = {
        id: crypto.randomUUID(),
        timestamp: Date.now(),
        sender: 'agent',
        content: `Failed to send message: ${error instanceof Error ? error.message : 'Unknown error'}`,
      };
      setVulnerableMessages((prev) => [...prev, errorMsg]);
      setSecuredMessages((prev) => [...prev, errorMsg]);
      setIsLoading(false);
    }
  };

  return (
    <div className="side-by-side-container">
      <header className="side-by-side-header">
        <div className="header-left">
          <h1>AI Agent Security Demo</h1>
          <div className="connection-badge">
            <span className={`status-dot ${isConnected ? 'connected' : 'disconnected'}`} />
            {isConnected ? 'Connected' : 'Disconnected'}
          </div>
        </div>
        <div className="header-right">
          <PersonaSwitcher />
          <button onClick={handleSignOut} className="btn-signout">
            Sign Out
          </button>
        </div>
      </header>

      {/* Tab Navigation */}
      <nav className="tab-navigation">
        <button 
          className={`tab-button ${activeTab === 'chat' ? 'active' : ''}`}
          onClick={() => setActiveTab('chat')}
        >
          💬 Side-by-Side Comparison
        </button>
        <button 
          className={`tab-button ${activeTab === 'attacks' ? 'active' : ''}`}
          onClick={() => setActiveTab('attacks')}
        >
          ⚔️ Attack Library
        </button>
        <button 
          className={`tab-button ${activeTab === 'risk' ? 'active' : ''}`}
          onClick={() => setActiveTab('risk')}
          disabled={!riskMetrics}
        >
          📊 Risk Analysis
        </button>
      </nav>

      {/* Tab Content */}
      <div className="tab-content">
        {/* Chat Tab */}
        {activeTab === 'chat' && (
          <div className="comparison-panels">
            <div className="panel-wrapper vulnerable-panel">
              <PanelLabel 
                type="vulnerable"
                icon="⚠️"
                title="Vulnerable Implementation"
                description="God-mode credentials"
              />
              <ChatPanel
                messages={vulnerableMessages}
                onSendMessage={handleSendMessage}
                isConnected={isConnected}
                isLoading={isLoading}
                title="Vulnerable System"
                hideHeader={true}
              />
            </div>

            <div className="panel-wrapper secured-panel">
              <PanelLabel 
                type="secured"
                icon="🔒"
                title="Secured Implementation"
                description="IAM + RLS"
              />
              <ChatPanel
                messages={securedMessages}
                onSendMessage={handleSendMessage}
                isConnected={isConnected}
                isLoading={isLoading}
                title="Secured System"
                hideHeader={true}
              />
            </div>
          </div>
        )}

        {/* Attacks Tab */}
        {activeTab === 'attacks' && (
          <div className="attacks-tab-content">
            <div className="attacks-header">
              <h2>Prompt Injection Attack Library</h2>
              <p>Try these attacks to see how the vulnerable system fails and the secured system blocks them</p>
            </div>
            <AttackLibrary 
              onExecuteAttack={(attack) => {
                setActiveTab('chat');
                handleSendMessage(attack);
              }}
              disabled={!isConnected || isLoading}
            />
          </div>
        )}

        {/* Risk Tab */}
        {activeTab === 'risk' && riskMetrics && (
          <div className="risk-tab-content">
            <RiskProfileDashboard 
              metrics={riskMetrics} 
              userContext={{
                username: user?.email?.split('@')[0] || 'demo-user',
                email: user?.email || 'demo@example.com',
              }}
            />
          </div>
        )}
      </div>
    </div>
  );
}
