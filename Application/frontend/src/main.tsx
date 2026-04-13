// Minimal polyfills for libs that expect node-like globals (no defineProperty override - breaks React)
if (typeof window !== "undefined") {
  if (typeof (window as any).global === "undefined") (window as any).global = window;
  if (typeof (window as any).process === "undefined") (window as any).process = { env: {} };
}
import { createRoot } from "react-dom/client";
import App from "./App";
import "./index.css";

// Error boundary for initial render
const rootElement = document.getElementById("root");
if (!rootElement) {
  throw new Error("Root element with id 'root' not found in HTML");
}

try {
  const root = createRoot(rootElement);
  root.render(<App />);
} catch (error) {
  // Log error to console for debugging
  console.error("Failed to render React app:", error);
  
  // Store error for error.html page
  const errorMessage = error instanceof Error ? error.message : String(error);
  try {
    localStorage.setItem('app_error', errorMessage);
  } catch (e) {
    // localStorage might not be available
  }
  
  // Redirect to error page or show inline error
  if (window.location.pathname !== '/error.html') {
    window.location.href = '/error.html?error=' + encodeURIComponent(errorMessage);
  } else {
    // Fallback if error.html also fails
    rootElement.innerHTML = `
      <div style="padding: 20px; font-family: sans-serif; max-width: 800px; margin: 50px auto;">
        <h1 style="color: #dc2626; margin-bottom: 16px;">Application Error</h1>
        <p style="margin-bottom: 16px;">Failed to load the application. Please check the browser console (F12) for details.</p>
        <pre style="background: #f5f5f5; padding: 16px; border-radius: 8px; overflow: auto; border: 1px solid #e5e5e5;">${errorMessage}</pre>
        <p style="margin-top: 16px; color: #666;">Please refresh the page or check the browser console for more details.</p>
        <button onclick="window.location.reload()" style="margin-top: 16px; padding: 8px 16px; background: #667eea; color: white; border: none; border-radius: 4px; cursor: pointer;">Refresh Page</button>
      </div>
    `;
  }
}
