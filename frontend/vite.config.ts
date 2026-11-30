import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [vue(), tailwindcss()],
  server: {
    port: 5274,
    proxy: {
      '/api': 'http://localhost:8400',
      '/media': 'http://localhost:8400',
    },
  },
})
