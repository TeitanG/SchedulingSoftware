import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // The API only allows this origin (CORS_ORIGINS): fail instead of switching to 5174
    port: 5173,
    strictPort: true,
  },
})
