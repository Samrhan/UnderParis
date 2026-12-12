import {defineConfig} from 'vite';

// Local map: relative paths (dist/ opens behind any static server), no third-party service.
export default defineConfig({
  base: './',
  worker: {format: 'es'},
  server: {host: '127.0.0.1', port: 5173},
  preview: {host: '127.0.0.1', port: 4173},
  build: {target: 'es2022', chunkSizeWarningLimit: 2500}
});
