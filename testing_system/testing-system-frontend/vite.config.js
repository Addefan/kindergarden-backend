import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  build: {
    rollupOptions: {
      output: {
        entryFileNames: `assets/js-bundle.js`,
        chunkFileNames: `assets/js-bundle.js`,
        assetFileNames: `assets/[name].[ext]`
      }
    }
  }
})
