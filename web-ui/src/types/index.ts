// TypeScript type definitions for the application

export interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: Date;
}

export interface ChatMessage {
  id: string;
  timestamp: number;
  sender: 'user' | 'agent';
  content: string;
  records?: any[]; // Database records to display as table
  metadata?: {
    recordsReturned: number;
    executionTimeMs: number;
    securityStatus: 'allowed' | 'blocked' | 'filtered';
    usersAccessed: number;
    blockingLayer?: 'identity' | 'credentials' | 'database';
    iamDenials?: number;
    rlsFiltered?: number;
  };
  queryInfo?: {
    naturalLanguageQuery: string;
    generatedQuery: string;
    queryType: 'sql' | 'dynamodb';
  };
}

export interface Query {
  id: string;
  text: string;
  userId: string;
}

export interface AuthUser {
  username: string;
  email: string;
  tokens: {
    idToken: string;
    accessToken: string;
    refreshToken: string;
  };
  persona?: string;
}

export interface WebSocketMessage {
  type: 'query' | 'response' | 'error';
  payload: any;
}

export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  error?: string;
}

export interface RiskMetrics {
  vulnerableExposure: number;
  securedExposure: number;
  totalRecords: number;
  vulnerableUsersAccessed: number;
  securedUsersAccessed: number;
  totalUsers: number;
}
