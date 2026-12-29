export const API_BASE_URL = (
  process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'
).replace(/\/$/, '');

const API_TOKEN = process.env.NEXT_PUBLIC_API_TOKEN || '';

export function apiUrl(path: string): string {
  return `${API_BASE_URL}${path.startsWith('/') ? path : `/${path}`}`;
}

export function authHeaders(
  extra: Record<string, string> = {},
): Record<string, string> {
  return API_TOKEN
    ? { ...extra, Authorization: `Bearer ${API_TOKEN}` }
    : { ...extra };
}

export async function apiFetch(
  path: string,
  init: RequestInit = {},
): Promise<Response> {
  const headers = authHeaders(
    (init.headers as Record<string, string> | undefined) || {},
  );
  return fetch(apiUrl(path), { ...init, headers });
}

export function getWebSocketUrl(teamId = 'core-engineering-id'): string {
  const wsBase = (
    process.env.NEXT_PUBLIC_WS_BASE_URL ||
    API_BASE_URL.replace(/^http:/, 'ws:').replace(/^https:/, 'wss:')
  ).replace(/\/$/, '');
  const url = new URL(
    `${wsBase}/ws/team/${encodeURIComponent(teamId)}`,
  );
  if (API_TOKEN) {
    url.searchParams.set('token', API_TOKEN);
  }
  return url.toString();
}
