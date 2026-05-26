# Web UI Source Structure

This directory contains the React + TypeScript frontend application.

## Directory Structure

```
src/
├── components/     # React components
│   ├── Chat interface components
│   ├── Authentication forms (SignIn, SignUp)
│   ├── Security visualization components
│   └── Shared UI components
│
├── services/       # API clients and external service integrations
│   ├── WebSocket client for real-time communication
│   ├── Cognito authentication service
│   └── API client utilities
│
├── hooks/          # Custom React hooks
│   ├── useAuth - Authentication state management
│   ├── useWebSocket - WebSocket connection management
│   └── useChat - Chat state management
│
├── types/          # TypeScript type definitions
│   └── index.ts - Shared interfaces and types
│
├── App.tsx         # Main application component with routing
└── main.tsx        # Application entry point
```

## Routing

The application uses React Router v7 for navigation:

- `/` - Redirects to sign-in page
- `/signin` - User authentication (sign in)
- `/signup` - User registration (sign up)
- `/chat` - Main chat interface (protected route)

## Next Steps

1. Implement authentication components (SignIn, SignUp)
2. Create WebSocket service for real-time communication
3. Build chat interface components
4. Add Cognito integration service
5. Implement custom hooks for state management
