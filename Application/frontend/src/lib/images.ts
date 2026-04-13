import { API_BASE_URL } from './queryClient';

/**
 * Convert a relative image URL to an absolute URL using the API base URL.
 * If the URL is already absolute, return it as-is.
 * 
 * @param imageUrl - The image URL (relative or absolute)
 * @returns The absolute image URL, or empty string if invalid
 */
export function getImageUrl(imageUrl: string | null | undefined): string {
  if (!imageUrl || typeof imageUrl !== 'string' || imageUrl.trim() === '') {
    return '';
  }
  
  const trimmedUrl = imageUrl.trim();
  
  // If already absolute URL, return as-is
  if (trimmedUrl.startsWith('http://') || trimmedUrl.startsWith('https://')) {
    return trimmedUrl;
  }
  
  // Same-origin paths (bundled assets, /assets/*, etc.) - return as-is
  // Only /uploads/* needs the API base URL
  if (!trimmedUrl.startsWith('/uploads/')) {
    return trimmedUrl.startsWith('/') ? trimmedUrl : `/${trimmedUrl}`;
  }
  
  const baseUrl = API_BASE_URL.endsWith('/') ? API_BASE_URL.slice(0, -1) : API_BASE_URL;
  const normalizedUrl = trimmedUrl.startsWith('/') ? trimmedUrl : `/${trimmedUrl}`;
  
  return `${baseUrl}${normalizedUrl}`;
}
