import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  build: {
    outDir: '../static/testing_system/testing-system-frontend/',
    rollupOptions: {
      output: {
        entryFileNames: `assets/js-bundle.js`,
        chunkFileNames: `assets/js-bundle.js`,
        assetFileNames: `assets/ts-css.[ext]`
      }
    }
  }
})
