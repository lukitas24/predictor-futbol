import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // Dentro de Docker, los cambios hechos desde Windows solo se notan mirando cada tanto.
    watch: process.env.VITE_POLLING ? { usePolling: true, interval: 500 } : undefined,
  },
})
