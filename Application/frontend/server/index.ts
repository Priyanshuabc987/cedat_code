import express, { type Request, Response, NextFunction } from "express";
import { registerRoutes } from "./routes";
import { serveStatic } from "./static";
import { createServer } from "http";

const app = express();
const httpServer = createServer(app);

declare module "http" {
  interface IncomingMessage {
    rawBody: unknown;
  }
}

app.use(
  express.json({
    verify: (req, _res, buf) => {
      req.rawBody = buf;
    },
  }),
);

app.use(express.urlencoded({ extended: false }));

export function log(message: string, source = "express") {
  const formattedTime = new Date().toLocaleTimeString("en-US", {
    hour: "numeric",
    minute: "2-digit",
    second: "2-digit",
    hour12: true,
  });

  console.log(`${formattedTime} [${source}] ${message}`);
}

app.use((req, res, next) => {
  const start = Date.now();
  const path = req.path;
  let capturedJsonResponse: Record<string, any> | undefined = undefined;

  const originalResJson = res.json;
  res.json = function (bodyJson, ...args) {
    capturedJsonResponse = bodyJson;
    return originalResJson.apply(res, [bodyJson, ...args]);
  };

  res.on("finish", () => {
    const duration = Date.now() - start;
    if (path.startsWith("/api")) {
      let logLine = `${req.method} ${path} ${res.statusCode} in ${duration}ms`;
      if (capturedJsonResponse) {
        logLine += ` :: ${JSON.stringify(capturedJsonResponse)}`;
      }

      log(logLine);
    }
  });

  next();
});

(async () => {
  await registerRoutes(httpServer, app);

  // importantly only setup vite in development and after
  // setting up all the other routes so the catch-all route
  // doesn't interfere with the other routes
  if (process.env.NODE_ENV === "production") {
    serveStatic(app);
  } else {
    const { setupVite } = await import("./vite");
    await setupVite(httpServer, app);
  }

  // Error handler must be AFTER all routes and middleware
  // But we need to be careful not to interfere with static file serving
  app.use((err: any, req: Request, res: Response, next: NextFunction) => {
    // Skip error handling for static file requests that failed
    // Let them fall through to the SPA fallback instead
    if (!req.path.startsWith('/api') && !res.headersSent) {
      // For non-API routes, try to serve index.html instead of error
      return next();
    }
    
    const status = err.status || err.statusCode || 500;
    const message = err.message || "Internal Server Error";

    // Log error for debugging but don't crash the server
    log(`Error ${status}: ${message}`, "error");
    
    // Only send response if headers haven't been sent
    if (!res.headersSent) {
      res.status(status).json({ message });
    }
    // Don't throw - this was causing server crashes and connection resets
  });

  // Handle server errors to prevent crashes - MUST be before listen()
  httpServer.on('error', (err: Error) => {
    log(`Server error: ${err.message}`, "error");
    // Don't crash - just log the error
  });

  // Handle client connection errors - MUST be before listen()
  // Don't close connections for client errors - just log them
  httpServer.on('clientError', (err: Error, socket: any) => {
    // Only log, don't close the connection - this prevents ERR_CONNECTION_RESET
    log(`Client error: ${err.message}`, "error");
    // Don't end the socket - let Express handle it
    // This prevents connection resets when serving static files
  });

  // ALWAYS serve the app on the port specified in the environment variable PORT
  // Other ports are firewalled. Default to 5000 if not specified.
  // this serves both the API and the client.
  // It is the only port that is not firewalled.
  const port = parseInt(process.env.PORT || "5000", 10);
  
  // Use standard listen() - reusePort is not supported in Node.js HTTP server
  httpServer.listen(port, "0.0.0.0", () => {
    log(`serving on port ${port}`);
  });

  // Handle uncaught exceptions to prevent crashes
  process.on('uncaughtException', (err: Error) => {
    log(`Uncaught Exception: ${err.message}`, "error");
    log(`Stack: ${err.stack}`, "error");
    // Don't exit - keep server running
  });

  // Handle unhandled promise rejections
  process.on('unhandledRejection', (reason: any, promise: Promise<any>) => {
    log(`Unhandled Rejection: ${reason}`, "error");
    // Don't exit - keep server running
  });
})();
