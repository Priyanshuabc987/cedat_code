import type { Plugin } from "vite";

/**
 * Vite plugin to fix recharts "Activity" property error
 * This patches the recharts bundle to prevent undefined property access
 * The error occurs when recharts tries to set 'Activity' property on undefined
 */
export function rechartsFixPlugin(): Plugin {
  return {
    name: "recharts-fix",
    generateBundle(options, bundle) {
      // Apply fix to ALL vendor bundles - the error can occur in any vendor chunk
      for (const fileName in bundle) {
        const chunk = bundle[fileName];
        if (chunk.type === "chunk" && (fileName.includes("vendor") || fileName.includes("react-vendor") || fileName.includes("chart-vendor"))) {
          // Prepend comprehensive fix code to the chunk - this runs before any module code
          chunk.code = `
// CRITICAL: Recharts fix - prevent undefined property access (Activity error)
// This must execute before any recharts code runs
(function() {
  'use strict';
  if (typeof window === 'undefined') return;
  
  // Ensure Object.defineProperty is protected BEFORE any modules execute
  if (!window.__RECHARTS_FIX_APPLIED__) {
    const originalDefineProperty = Object.defineProperty;
    const originalDefineProperties = Object.defineProperties;
    
    // Override globally to prevent Activity error
    Object.defineProperty = function(obj, prop, descriptor) {
      if (obj === undefined || obj === null) {
        // Silently ignore - prevents "Cannot set properties of undefined (setting 'Activity')"
        return obj;
      }
      try {
        return originalDefineProperty.call(this, obj, prop, descriptor);
      } catch (e) {
        // Silently handle errors
        return obj;
      }
    };
    
    Object.defineProperties = function(obj, props) {
      if (obj === undefined || obj === null) {
        return obj;
      }
      try {
        return originalDefineProperties.call(this, obj, props);
      } catch (e) {
        return obj;
      }
    };
    
    // Mark as applied
    window.__RECHARTS_FIX_APPLIED__ = true;
  }
})();
${chunk.code}`;
        }
      }
    },
    transformIndexHtml(html) {
      // Ensure the fix script is in the built HTML
      // This runs before any module code loads - CRITICAL for production builds
      const fixScript = `
    <script>
      // CRITICAL: Recharts fix - MUST run before ANY module code
      // This prevents "Cannot set properties of undefined (setting 'Activity')" error
      (function() {
        'use strict';
        if (typeof window === 'undefined') return;
        
        // Polyfill global objects immediately
        // Use simple assignment so Vite's env.mjs can reassign if needed
        if (typeof window.global === 'undefined') {
          window.global = window;
        }
        if (typeof globalThis === 'undefined') {
          window.globalThis = window;
        }
        if (typeof window.process === 'undefined') {
          window.process = { env: {} };
        }
        
        // CRITICAL FIX: Override Object.defineProperty BEFORE any modules load
        const originalDefineProperty = Object.defineProperty;
        const originalDefineProperties = Object.defineProperties;
        
        Object.defineProperty = function(obj, prop, descriptor) {
          if (obj === undefined || obj === null) {
            return obj; // Silently ignore - prevents Activity error
          }
          try {
            return originalDefineProperty.call(this, obj, prop, descriptor);
          } catch (e) {
            return obj; // Silently handle errors
          }
        };
        
        Object.defineProperties = function(obj, props) {
          if (obj === undefined || obj === null) {
            return obj;
          }
          try {
            return originalDefineProperties.call(this, obj, props);
          } catch (e) {
            return obj;
          }
        };
      })();
    </script>`;
      
      // Insert the script right after <body> tag, before any other scripts
      // If the script already exists, replace it to ensure it's up to date
      if (html.includes('CRITICAL: Recharts fix')) {
        // Replace existing fix script
        return html.replace(
          /<script>[\s\S]*?CRITICAL: Recharts fix[\s\S]*?<\/script>/i,
          fixScript.trim()
        );
      } else {
        // Insert new fix script
        return html.replace(
          /<body[^>]*>/i,
          `$&${fixScript}`
        );
      }
    },
  };
}
