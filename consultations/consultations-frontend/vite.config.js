import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import htmlPurge from 'vite-plugin-purgecss';

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react(), htmlPurge()],
  build: {
    outDir: '../static/consultations-frontend/',
    rollupOptions: {
      output: {
        entryFileNames: `assets/js-bundle.js`,
        chunkFileNames: `assets/js-bundle.js`,
        assetFileNames: `assets/ts-css.[ext]`
      }
    }
  }
})
