import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// /api іде через Vite на бекенд: браузер бачить один домен, кука сесії йде сама, CORS не потрібен
export default defineConfig({
  plugins: [react()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    proxy: { '/api': process.env.API_URL ?? 'http://127.0.0.1:8000' },
  },
})
