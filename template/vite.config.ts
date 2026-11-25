import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({
  base: './', plugins: [react()], clearScreen: false,
  server: { port: __PORT__, strictPort: true },
  build: { target: 'es2022', sourcemap: false },
  test: { environment: 'jsdom', include: ['tests/**/*.test.{ts,tsx}', 'kit/checks/**/*.test.{ts,tsx}'] },
})
