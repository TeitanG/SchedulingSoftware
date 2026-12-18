import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import tailwindcss from '@tailwindcss/vite'
import path from 'path'

// https://vite.dev/config/
export default defineConfig({
 plugins: [react(), tailwindcss()],
 resolve: {
  alias: {
   '@': path.resolve(import.meta.dirname, './src')
  },
 },
 server: {
  // The API only allows this origin (CORS_ORIGINS): fail instead of switching to 5174
  port: 5173,
  strictPort: true,
 },
})
