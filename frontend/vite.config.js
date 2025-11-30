// frontend/vite.config.js

import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react( )],
  
  // ESTA SEÇÃO É CRÍTICA
  server: {
    port: 3000, 
    proxy: {
      // O caminho deve ser exatamente '/api/v1'
      '/api/v1': {
        target: 'http://localhost:8000', // Porta do seu servidor Django
        changeOrigin: true,
        secure: false,
      }
    }
  }
} )
