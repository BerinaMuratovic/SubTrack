import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // The backend allows only this port, so stop if it is already in use.
    port: 5173,
    strictPort: true,
  },
})
