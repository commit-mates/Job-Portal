const configuredApiBase = import.meta.env.VITE_API_BASE_URL;
const API_ROOT = configuredApiBase
  ? `${configuredApiBase.startsWith('http') ? '' : 'https://'}${configuredApiBase.replace(/\/+$/, '')}/api`
  : '/api';

export async function apiRequest(path, options = {}) {
  const token = localStorage.getItem('jobs-portal-token');
  const headers = new Headers(options.headers || {});
  headers.set('Accept', 'application/json');

  if (token) headers.set('Authorization', `Bearer ${token}`);

  // The browser must set the multipart boundary for FormData uploads itself.
  if (options.body && !(options.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json');
  }

  let response;
  try {
    response = await fetch(`${API_ROOT}${path}`, { ...options, headers });
  } catch {
    throw new Error('Cannot reach the API. Check your connection and try again.');
  }

  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(payload.error || payload.message || `Request failed (${response.status}).`);
    error.status = response.status;
    throw error;
  }
  return payload;
}
