import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import path from "path";
import runtimeErrorOverlay from "@replit/vite-plugin-runtime-error-modal";
import { metaImagesPlugin } from "./vite-plugin-meta-images";

const plugins = [
  react(),
  runtimeErrorOverlay(),
  tailwindcss(),
  metaImagesPlugin(),
];

// Replit plugins are optional and only needed in Replit environment
// They're commented out for local development to avoid async import issues
// if (process.env.NODE_ENV !== "production" && process.env.REPL_ID !== undefined) {
//   plugins.push(...);
// }

export default defineConfig({
  plugins,
  define: {
    global: 'globalThis',
    'process.env': '{}',
  },
  resolve: {
    alias: {
      "@": path.resolve(import.meta.dirname, "src"),
      "@shared": path.resolve(import.meta.dirname, "shared"),
      "@assets": path.resolve(import.meta.dirname, "assets"),
    },
  },
  css: {
    postcss: {
      plugins: [],
    },
  },
  root: path.resolve(import.meta.dirname),
  build: {
    outDir: path.resolve(import.meta.dirname, "dist"),
    emptyOutDir: true,
    commonjsOptions: {
      include: [/recharts/, /node_modules/],
      transformMixedEsModules: true,
    },
    rollupOptions: {
      output: {
        manualChunks: (id) => {
          // Keep React + react-dom in main vendor chunk to avoid "Children"/"Activity" on undefined
          if (id.includes('node_modules')) {
            if (id.includes('wouter')) return 'router-vendor';
            if (id.includes('@radix-ui')) return 'ui-vendor';
            if (id.includes('react-hook-form') || id.includes('@hookform') || id.includes('zod')) return 'form-vendor';
            if (id.includes('@tanstack/react-query')) return 'query-vendor';
            if (id.includes('framer-motion')) return 'animation-vendor';
            if (id.includes('date-fns')) return 'date-vendor';
            if (id.includes('recharts')) return 'chart-vendor';
            return 'vendor';
          }
          if (id.includes('/hooks/useAuth') || id.includes('/components/auth')) return 'auth';
          if (id.includes('/pages/AdminDashboard') || id.includes('/components/admin')) return 'admin';
        },
      },
    },
    chunkSizeWarningLimit: 600,
  },
  server: {
    host: "0.0.0.0",  // Listen on all interfaces
    port: 3000,
    strictPort: false,  // Don't fail if port is in use, try next available
    allowedHosts: true,
    fs: {
      strict: true,
      deny: ["**/.*"],
    },
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        secure: false,
      },
      "/uploads": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        secure: false,
      },
    },
    hmr: {
      clientPort: 3000,  // Ensure HMR uses correct port
    },
  },
});
