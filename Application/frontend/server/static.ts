import express, { type Express } from "express";
import fs from "fs";
import path from "path";

export function serveStatic(app: Express) {
  // __dirname in compiled JS will be /app/dist (where index.cjs is located)
  // Frontend build is at /app/dist/public/
  const distPath = path.resolve(__dirname, "public");
  
  // Log the path for debugging
  console.log(`[Static] Serving static files from: ${distPath}`);
  console.log(`[Static] __dirname is: ${__dirname}`);
  
  if (!fs.existsSync(distPath)) {
    console.error(`[Static] ERROR: Build directory not found: ${distPath}`);
    console.error(`[Static] Current directory contents:`, fs.readdirSync(__dirname));
    throw new Error(
      `Could not find the build directory: ${distPath}, make sure to build the frontend first`,
    );
  }

  // Log what files are in the dist directory
  const distContents = fs.readdirSync(distPath);
  console.log(`[Static] Build directory contents:`, distContents);
  
  // Add request logging middleware for debugging
  app.use((req, res, next) => {
    // Only log static file requests (not API)
    if (!req.path.startsWith('/api')) {
      // Log the request but don't block it
      res.on('finish', () => {
        if (res.statusCode >= 400) {
          console.log(`[Static] ${req.method} ${req.path} -> ${res.statusCode}`);
        }
      });
    }
    next();
  });

  // Serve static files with proper error handling
  // This will serve files like /assets/..., /index.html, etc.
  app.use(express.static(distPath, {
    maxAge: '1y', // Cache static assets
    etag: true,
    lastModified: true,
    setHeaders: (res, filePath) => {
      // Set proper content types
      if (filePath.endsWith('.js')) {
        res.setHeader('Content-Type', 'application/javascript; charset=utf-8');
      } else if (filePath.endsWith('.css')) {
        res.setHeader('Content-Type', 'text/css; charset=utf-8');
      } else if (filePath.endsWith('.html')) {
        res.setHeader('Content-Type', 'text/html; charset=utf-8');
      } else if (filePath.endsWith('.ico')) {
        res.setHeader('Content-Type', 'image/x-icon');
      }
    },
    // Don't throw errors - let them fall through to next middleware
    fallthrough: true,
  }));
  
  // Add error handling middleware specifically for static files
  app.use((req, res, next) => {
    // Only handle errors for static file requests (not API)
    if (!req.path.startsWith('/api')) {
      // If static file wasn't found, continue to SPA fallback
      // Don't call next() with error - just continue
      return next();
    }
    next();
  });

  // Serve error.html if it exists
  app.get("/error.html", (req, res) => {
    const errorPath = path.resolve(distPath, "error.html");
    if (fs.existsSync(errorPath)) {
      return res.sendFile(errorPath);
    }
    // Fallback to index.html if error.html doesn't exist
    const indexPath = path.resolve(distPath, "index.html");
    if (fs.existsSync(indexPath)) {
      return res.sendFile(indexPath);
    }
    res.status(404).json({ error: 'Not found' });
  });

  // SPA fallback: serve index.html for all non-API routes
  // This must be AFTER express.static() so static files are served first
  app.get("*", (req, res, next) => {
    // Skip API requests - let them go to the proxy/error handler
    if (req.path.startsWith('/api')) {
      return next();
    }
    
    // For all other routes, serve index.html (SPA routing)
    // This handles both 404s from static files and SPA routes
    const indexPath = path.resolve(distPath, "index.html");
    
    if (!fs.existsSync(indexPath)) {
      console.error(`[Static] ERROR: index.html not found at: ${indexPath}`);
      if (!res.headersSent) {
        return res.status(404).json({ error: 'Not found' });
      }
      return;
    }
    
    // Only log for non-asset requests to reduce noise
    if (!req.path.startsWith('/assets') && !req.path.includes('.')) {
      console.log(`[Static] Serving index.html for route: ${req.path}`);
    }
    
    // Send index.html - this is safe and won't cause connection resets
    res.sendFile(indexPath, (err) => {
      if (err && !res.headersSent) {
        console.error('[Static] Error sending index.html:', err.message);
        // Don't send error response if headers already sent
        if (!res.headersSent) {
          res.status(500).json({ error: 'Internal server error' });
        }
      }
    });
  });
}
