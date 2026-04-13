import { QueryClient, QueryFunction } from "@tanstack/react-query";

// Get JWT token from localStorage
function getAuthToken(): string | null {
  return localStorage.getItem("auth_token");
}

// Set JWT token in localStorage
export function setAuthToken(token: string): void {
  localStorage.setItem("auth_token", token);
}

// Remove JWT token from localStorage
export function removeAuthToken(): void {
  localStorage.removeItem("auth_token");
}

// Canonical backend: Lambda URL. Override with VITE_API_URL only for local dev (e.g. http://127.0.0.1:8000).
const DEFAULT_BACKEND = "https://fmw2otji6ux5cmm3nlt2m3r2fe0yqvvx.lambda-url.ap-south-1.on.aws";
function getApiBaseUrl(): string {
  try {
    const v = (import.meta as any).env?.VITE_API_URL;
    const s = typeof v === "string" ? v.trim() : "";
    // Empty = use canonical Lambda backend
    if (s === "" || s === "undefined") return DEFAULT_BACKEND;
    // "proxy" = use relative URLs (Vite dev proxy only)
    if (s === "proxy") return "";
    if (s.startsWith("http")) return s.replace(/\/+$/, "");
  } catch (_) {}
  return DEFAULT_BACKEND;
}
export const API_BASE_URL = getApiBaseUrl();

async function throwIfResNotOk(res: Response) {
  if (!res.ok) {
    let errorMessage = res.statusText;
    try {
      const text = await res.text();
      if (text) {
        // Try to parse as JSON first
        try {
          const json = JSON.parse(text);
          // FastAPI returns errors in {detail: "message"} format
          errorMessage = json.detail || json.message || text;
        } catch {
          // If not JSON, use the text as-is
          errorMessage = text;
        }
      }
    } catch {
      // If reading fails, use statusText
      errorMessage = res.statusText;
    }
    throw new Error(errorMessage);
  }
}

export async function apiRequest(
  method: string,
  url: string,
  data?: unknown | undefined,
  requiresAuth: boolean = true,
): Promise<Response> {
  const headers: Record<string, string> = {};

  // Handle FormData - don't JSON.stringify and don't set Content-Type (browser will set boundary)
  const isFormData = data instanceof FormData;

  if (data && !isFormData) {
    headers["Content-Type"] = "application/json";
  }

  if (requiresAuth) {
    const token = getAuthToken();
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
  }

  // Always use full backend URL so frontend connects reliably
  const fullUrl = url.startsWith("http") ? url : `${API_BASE_URL}${url}`;

  const res = await fetch(fullUrl, {
    method,
    headers,
    body: data ? (isFormData ? data : JSON.stringify(data)) : undefined,
    credentials: "include",
  });

  await throwIfResNotOk(res);
  return res;
}

type UnauthorizedBehavior = "returnNull" | "throw";
export const getQueryFn: <T>(options: {
  on401: UnauthorizedBehavior;
  requiresAuth?: boolean;
}) => QueryFunction<T> =
  ({ on401: unauthorizedBehavior, requiresAuth = true }) =>
  async ({ queryKey }) => {
    const url = queryKey.join("/") as string;
    const fullUrl = url.startsWith("http") ? url : `${API_BASE_URL}${url}`;
    
    const headers: Record<string, string> = {};
    if (requiresAuth) {
      const token = getAuthToken();
      if (token) {
        headers["Authorization"] = `Bearer ${token}`;
      }
    }
    
    const res = await fetch(fullUrl, {
      headers,
      credentials: "include",
    });

    if (unauthorizedBehavior === "returnNull" && res.status === 401) {
      return null;
    }

    await throwIfResNotOk(res);
    return await res.json();
  };

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      // Don't set a default queryFn - individual hooks provide their own
      refetchInterval: false,
      refetchOnWindowFocus: false,
      staleTime: Infinity,
      retry: false,
    },
    mutations: {
      retry: false,
    },
  },
});
