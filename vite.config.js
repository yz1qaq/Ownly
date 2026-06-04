import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

const defaultOwnlyConfig = {
  devServer: {
    host: '0.0.0.0',
    port: 5173,
  },
  previewServer: {
    host: '0.0.0.0',
    port: 4173,
  },
  apiServer: {
    host: '127.0.0.1',
    port: 8001,
  },
};

async function loadOwnlyConfig() {
  try {
    const localConfig = await import('./ownly.config.js');
    return { ...defaultOwnlyConfig, ...localConfig.default };
  } catch {
    return defaultOwnlyConfig;
  }
}

export default defineConfig(async () => {
  const ownlyConfig = await loadOwnlyConfig();

  return {
  plugins: [react()],
  server: {
    host: ownlyConfig.devServer.host,
    port: ownlyConfig.devServer.port,
    proxy: {
      '/api': `http://${ownlyConfig.apiServer.host}:${ownlyConfig.apiServer.port}`,
      '/uploads': `http://${ownlyConfig.apiServer.host}:${ownlyConfig.apiServer.port}`,
      '/generated': `http://${ownlyConfig.apiServer.host}:${ownlyConfig.apiServer.port}`,
      '/temp': `http://${ownlyConfig.apiServer.host}:${ownlyConfig.apiServer.port}`,
    },
  },
  preview: {
    host: ownlyConfig.previewServer.host,
    port: ownlyConfig.previewServer.port,
  },
  };
});
