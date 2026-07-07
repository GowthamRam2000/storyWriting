const configuredBase = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

export const API_BASE = configuredBase.endsWith("/api/v1")
  ? configuredBase.replace(/\/$/, "")
  : `${configuredBase.replace(/\/$/, "")}/api/v1`;

export function apiUrl(path: string) {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${API_BASE}${normalizedPath}`;
}
