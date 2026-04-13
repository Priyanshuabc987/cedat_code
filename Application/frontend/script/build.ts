import { build as viteBuild } from "vite";
import { rm } from "fs/promises";
import path from "path";

/**
 * Build script for frontend - TypeScript/React only
 * No Express.js server - just static files
 */
async function buildFrontend() {
  // Build from frontend directory, output dist inside frontend
  const distPath = path.resolve(import.meta.dirname, "..", "dist");
  await rm(distPath, { recursive: true, force: true });

  console.log("Building frontend (TypeScript/React)...");
  await viteBuild();
  
  console.log("✓ Build complete! Static files in dist/");
}

buildFrontend().catch((err) => {
  console.error(err);
  process.exit(1);
});
