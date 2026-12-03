
import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')

  const target =
    env.BACKEND_URL || 'http://127.0.0.1:8000'

  const proxy = {
    '/api': {
      target,
      changeOrigin: true
    }
  }

  return {
    plugins: [react()],

    server: {
      host: true,
      port: 5173,
      strictPort: true,
      proxy
    },

    preview: {
      host: '127.0.0.1',
      proxy
    }
  }
})
