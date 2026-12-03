import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Build estático que luego sirve Nginx en la EC2 del front.
export default defineConfig({
  plugins: [react()],
})
