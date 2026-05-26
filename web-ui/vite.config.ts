import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  // Load env file based on `mode` in the current working directory.
  const env = loadEnv(mode, process.cwd(), '')
  
  return {
    plugins: [react()],
    server: {
      port: 3000,
      host: true,
    },
    define: {
      // Fix for amazon-cognito-identity-js in browser
      'global': 'globalThis',
      // Expose environment variables to the client
      'import.meta.env.VITE_AWS_REGION': JSON.stringify(env.VITE_AWS_REGION),
      'import.meta.env.VITE_USER_POOL_ID': JSON.stringify(env.VITE_USER_POOL_ID),
      'import.meta.env.VITE_CLIENT_ID': JSON.stringify(env.VITE_CLIENT_ID),
      'import.meta.env.VITE_COGNITO_DOMAIN': JSON.stringify(env.VITE_COGNITO_DOMAIN),
      'import.meta.env.VITE_WEBSOCKET_URL': JSON.stringify(env.VITE_WEBSOCKET_URL),
      'import.meta.env.VITE_API_GATEWAY_URL': JSON.stringify(env.VITE_API_GATEWAY_URL),
    },
  }
})
