import type { Express } from "express";
import { createServer, type Server } from "http";
import { createProxyMiddleware } from "http-proxy-middleware";
import { storage } from "./storage";

export async function registerRoutes(
  httpServer: Server,
  app: Express
): Promise<Server> {
  // Proxy API and /uploads to backend in production
  // In development, Vite handles this via vite.config.ts proxy
  if (process.env.NODE_ENV === "production") {
    const backendUrl = process.env.BACKEND_URL || "http://backend:8000";

    app.use(
      "/api",
      createProxyMiddleware({
        target: backendUrl,
        changeOrigin: true,
        pathRewrite: { "^/api": "/api" },
        onError: (err, req, res) => {
          console.error("Proxy error:", err.message);
          if (!res.headersSent) {
            res.status(500).json({ error: "Backend service unavailable", message: err.message });
          }
        },
      })
    );

    app.use(
      "/uploads",
      createProxyMiddleware({
        target: backendUrl,
        changeOrigin: true,
        onError: (err, req, res) => {
          console.error("Proxy error:", err.message);
          if (!res.headersSent) {
            res.status(500).json({ error: "Backend service unavailable", message: err.message });
          }
        },
      })
    );
  }

  // put application routes here
  // prefix all routes with /api

  // use storage to perform CRUD operations on the storage interface
  // e.g. storage.insertUser(user) or storage.getUserByUsername(username)

  return httpServer;
}
