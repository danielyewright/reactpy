import { fileURLToPath } from 'node:url';
import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';

const envDir = fileURLToPath(new URL('../', import.meta.url));

export default defineConfig(({ mode, command }) => {
  const env = { ...loadEnv(mode, envDir, ''), ...process.env };
  const required = command === 'serve'
    ? ['APP_NAME', 'WEB_HOST', 'WEB_PORT', 'API_HOST', 'API_PORT']
    : ['APP_NAME'];
  for (const key of required) {
    if (!env[key]) throw new Error(`Missing required configuration in root .env: ${key}`);
  }
  const escapeHtml = (value) => value.replace(/[&<>"']/g, (character) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  })[character]);
  // Only the public application name is inserted into the browser bundle.
  return {
    plugins: [react(), {
      name: 'app-title',
      transformIndexHtml: (html) => html.replace('__APP_TITLE__', escapeHtml(env.APP_NAME)),
    }],
    envDir,
    server: command === 'serve' ? {
      host: env.WEB_HOST, port: Number(env.WEB_PORT), strictPort: true,
      proxy: { '/api': `http://${['0.0.0.0', '::'].includes(env.API_HOST) ? '127.0.0.1' : env.API_HOST.includes(':') ? `[${env.API_HOST}]` : env.API_HOST}:${env.API_PORT}` },
    } : undefined,
  };
});
