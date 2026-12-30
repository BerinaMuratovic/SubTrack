import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // The backend allows only this port, so stop if it is already in use.
    port: 5173,
    strictPort: true,
    // The browser sees only one website, which the login cookie needs.
    // Example: /api/health is forwarded to http://127.0.0.1:8000/health
    proxy: {
      '^/api/': {
        target: 'http://127.0.0.1:8000',
        rewrite: (path) => path.replace('/api', ''),
      },
    },
  },
})
