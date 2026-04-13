import type { Plugin } from 'vite';
import fs from 'fs';
import path from 'path';

/**
 * Vite plugin that updates og:image, twitter:image, canonical, og:url, and sitemap
 * to use the correct site URL (VITE_SITE_URL, Replit domain, or default cedat.in).
 */
export function metaImagesPlugin(): Plugin {
  return {
    name: 'vite-plugin-meta-images',
    transformIndexHtml(html) {
      const baseUrl = getDeploymentUrl();
      if (!baseUrl) {
        log('[meta-images] no deployment URL found, using defaults in index.html');
        return html;
      }

      // Check if opengraph image exists in public directory
      const publicDir = path.resolve(process.cwd(), 'public');
      const opengraphPngPath = path.join(publicDir, 'opengraph.png');
      const opengraphJpgPath = path.join(publicDir, 'opengraph.jpg');
      const opengraphJpegPath = path.join(publicDir, 'opengraph.jpeg');

      let imageExt: string | null = null;
      if (fs.existsSync(opengraphPngPath)) {
        imageExt = 'png';
      } else if (fs.existsSync(opengraphJpgPath)) {
        imageExt = 'jpg';
      } else if (fs.existsSync(opengraphJpegPath)) {
        imageExt = 'jpeg';
      }

      if (!imageExt) {
        log('[meta-images] OpenGraph image not found, skipping meta tag updates');
        return html;
      }

      const imageUrl = `${baseUrl}/opengraph.${imageExt}`;

      log('[meta-images] updating meta tags with base URL:', baseUrl);

      // Update og:image and twitter:image to absolute URLs
      html = html.replace(
        /<meta\s+property="og:image"\s+content="[^"]*"\s*\/>/g,
        `<meta property="og:image" content="${imageUrl}" />`
      );
      html = html.replace(
        /<meta\s+name="twitter:image"\s+content="[^"]*"\s*\/>/g,
        `<meta name="twitter:image" content="${imageUrl}" />`
      );

      // Update canonical and og:url for SEO
      html = html.replace(
        /<link\s+rel="canonical"\s+href="[^"]*"\s*\/>/g,
        `<link rel="canonical" href="${baseUrl}/" />`
      );
      html = html.replace(
        /<meta\s+property="og:url"\s+content="[^"]*"\s*\/>/g,
        `<meta property="og:url" content="${baseUrl}/" />`
      );

      // Update JSON-LD and sitemap URLs
      html = html.replace(/https:\/\/cedat\.in/g, baseUrl.replace(/\/$/, ''));

      return html;
    },
  };
}

function getDeploymentUrl(): string | null {
  // VITE_SITE_URL for production (Amplify, custom domain)
  const siteUrl = process.env.VITE_SITE_URL;
  if (siteUrl) {
    const url = siteUrl.replace(/\/$/, '');
    log('[meta-images] using VITE_SITE_URL:', url);
    return url;
  }

  if (process.env.REPLIT_INTERNAL_APP_DOMAIN) {
    const url = `https://${process.env.REPLIT_INTERNAL_APP_DOMAIN}`;
    log('[meta-images] using Replit internal domain:', url);
    return url;
  }

  if (process.env.REPLIT_DEV_DOMAIN) {
    const url = `https://${process.env.REPLIT_DEV_DOMAIN}`;
    log('[meta-images] using Replit dev domain:', url);
    return url;
  }

  return null;
}

function log(...args: any[]): void {
  if (process.env.NODE_ENV === 'production') {
    console.log(...args);
  }
}
