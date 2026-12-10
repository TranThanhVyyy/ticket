import react from '@vitejs/plugin-react'
import { defineConfig, type ConfigEnv } from 'vite'

export default defineConfig(({ command }: ConfigEnv) => ({
  base: command === 'build' ? '/static/frontend/' : '/',
  plugins: [react()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: false,
      },
    },
  },
  build: {
    outDir: 'dist/frontend',
    emptyOutDir: true,
  },
}))
