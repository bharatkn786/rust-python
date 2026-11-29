import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  // All /api calls go straight to the FastAPI server in dev mode.
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
  build: {
    // Output goes into ../backend/frontend-dist so FastAPI can serve it.
    outDir: '../backend/frontend-dist',
    emptyOutDir: true,
  },
})