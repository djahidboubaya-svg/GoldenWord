import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {  // <-- الكائن `server` يجب أن يكون داخل `defineConfig`
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        secure: false,
        rewrite: (path) => path.replace(/^\/api/, '')  // (اختياري) يحذف `/api` من المسار
      }
    }
  }
})