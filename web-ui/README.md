# Production AI Agent Security Demo - Web UI

This is the React + TypeScript web interface for the Production AI Agent Security Demo. It provides a real-time chat interface for interacting with AI agents and demonstrating security patterns.

## Technology Stack

- **Framework**: React 19 with TypeScript
- **Build Tool**: Vite 8
- **State Management**: React Context API (to be implemented)
- **WebSocket**: Native WebSocket API
- **Authentication**: AWS Cognito integration
- **Styling**: Tailwind CSS (to be added)

## Prerequisites

- Node.js 20.19+ or 22.12+ (required by Vite 8)
- npm 10.8+

## Setup Instructions

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment Variables

Copy the example environment file and fill in your AWS configuration:

```bash
cp .env.example .env
```

Edit `.env` with your actual AWS values:

```env
VITE_AWS_REGION=us-east-1
VITE_USER_POOL_ID=us-east-1_XXXXXXXXX
VITE_CLIENT_ID=your-cognito-client-id
VITE_COGNITO_DOMAIN=your-cognito-domain.auth.us-east-1.amazoncognito.com
VITE_WEBSOCKET_URL=wss://your-websocket-api-id.execute-api.us-east-1.amazonaws.com/production
VITE_API_GATEWAY_URL=https://your-api-id.execute-api.us-east-1.amazonaws.com/production
```

### 3. Run Development Server

```bash
npm run dev
```

The application will be available at `http://localhost:3000`

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Project Structure

```
web-ui/
├── src/
│   ├── components/     # React components
│   ├── contexts/       # React contexts for state management
│   ├── hooks/          # Custom React hooks
│   ├── services/       # API and WebSocket services
│   ├── types/          # TypeScript type definitions
│   ├── utils/          # Utility functions
│   ├── App.tsx         # Main application component
│   ├── main.tsx        # Application entry point
│   └── vite-env.d.ts   # Vite environment types
├── public/             # Static assets
├── .env.example        # Example environment variables
├── vite.config.ts      # Vite configuration
└── package.json        # Dependencies and scripts
```

## Features

### Phase 1: Core Chat Interface
- Dual chat panels (vulnerable vs secured)
- Real-time messaging with WebSocket
- Message history and metadata display

### Phase 2: Authentication
- AWS Cognito sign-up/sign-in
- JWT token management
- User session handling

### Phase 3: Security Visualization
- Attack attempt indicators
- Security layer visualization
- Real-time logs and metrics

### Phase 4: Advanced Features
- Prompt injection library
- Query pretty-printing
- Risk profile dashboard

## Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `VITE_AWS_REGION` | AWS region for services | `us-east-1` |
| `VITE_USER_POOL_ID` | Cognito User Pool ID | `us-east-1_XXXXXXXXX` |
| `VITE_CLIENT_ID` | Cognito App Client ID | `abc123def456...` |
| `VITE_COGNITO_DOMAIN` | Cognito hosted UI domain | `demo.auth.us-east-1.amazoncognito.com` |
| `VITE_WEBSOCKET_URL` | WebSocket API Gateway URL | `wss://xxx.execute-api.us-east-1.amazonaws.com/production` |
| `VITE_API_GATEWAY_URL` | REST API Gateway URL | `https://xxx.execute-api.us-east-1.amazonaws.com/production` |

## Development Notes

### Styling for Livestream
- Minimum font size: 16px for body text, 24px for headings
- High contrast colors for visibility
- WCAG AAA compliance for text contrast
- Large, clear visual indicators

### WebSocket Protocol
- Connection with JWT token authentication
- Message types: `query`, `response`, `error`, `log`, `metric`
- Automatic reconnection with exponential backoff

### Security Considerations
- All API calls authenticated with Cognito JWT
- Environment variables never committed to git
- HTTPS/WSS only in production
- CORS configured for production domain

## Troubleshooting

### Node.js Version Error
If you see "Unsupported engine" warnings, upgrade Node.js:
```bash
nvm install 22.12
nvm use 22.12
```

### Native Binding Error
If you see "Cannot find native binding" errors:
```bash
rm -rf node_modules package-lock.json
npm install
```

### WebSocket Connection Issues
- Verify `VITE_WEBSOCKET_URL` is correct
- Check JWT token is valid and not expired
- Ensure API Gateway authorizer is configured

## Next Steps

1. Add Tailwind CSS for styling
2. Implement authentication components
3. Create WebSocket service
4. Build chat interface components
5. Add security visualization components

## License

This project is part of the Production AI Agent Security Demo.
