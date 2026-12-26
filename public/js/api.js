const API_BASE = '/api/v1/gw';

export function getToken() { return localStorage.getItem('talenttrack_token'); }
export function setToken(token) { localStorage.setItem('talenttrack_token', token); }
export function removeToken() { localStorage.removeItem('talenttrack_token'); }
export function getTenantId() { return localStorage.getItem('talenttrack_tenant_id') || 'tenant-rit'; }
export function getUser() {
  try { return JSON.parse(localStorage.getItem('talenttrack_user') || '{}'); }
  catch { return {}; }
}

export function esc(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

let isRefreshing = false;

export async function apiFetch(endpoint, options = {}, isRetry = false) {
  const token = getToken();
  const tenantId = getTenantId();

  const headers = {
    'Content-Type': 'application/json',
    'X-Tenant-ID': tenantId,
    'X-TT-Gateway': 'talenttrack-spa-v1',
    'X-Requested-With': 'XMLHttpRequest',
    ...(options.headers || {})
  };
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${endpoint}`, { ...options, headers });
  const data = await res.json().catch(() => ({}));

  if (!res.ok) {
    if (res.status === 503 && !isRetry) {
      await new Promise(r => setTimeout(r, 1200));
      return apiFetch(endpoint, options, true);
    }
    if (res.status === 401 && !isRetry && endpoint !== '/auth/login' && endpoint !== '/auth/refresh') {
      if (!isRefreshing) {
        isRefreshing = true;
        try {
          const rRes = await fetch(`${API_BASE}/auth/refresh`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              'X-Tenant-ID': tenantId,
              'X-TT-Gateway': 'talenttrack-spa-v1',
              'X-Requested-With': 'XMLHttpRequest'
            }
          });
          const rData = await rRes.json().catch(() => ({}));
          isRefreshing = false;
          if (rRes.ok && rData.token) {
            setToken(rData.token);
            return apiFetch(endpoint, options, true);
          }
        } catch {
          isRefreshing = false;
        }
      }
      removeToken();
      localStorage.removeItem('talenttrack_user');
      window.location.href = '/login';
      throw new Error('Session expired. Please sign in again.');
    }
    throw new Error(data.message || `Request failed (${res.status})`);
  }
  return data;
}

export function requireAuth(allowedRoles = []) {
  const token = getToken();
  if (!token) { window.location.href = '/login'; return null; }
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    if (allowedRoles.length && !allowedRoles.includes(payload.role)) {
      window.location.href = '/login';
      return null;
    }
    const user = getUser();
    document.documentElement.setAttribute('data-role', payload.role);
    const theme = localStorage.getItem('tt_theme') || 'dark';
    document.documentElement.setAttribute('data-theme', theme);
    return { ...user, role: payload.role, id: payload.id, name: user.name || payload.name };
  } catch {
    window.location.href = '/login';
    return null;
  }
}

export function signOut() {
  removeToken();
  localStorage.removeItem('talenttrack_user');
  window.location.href = '/login';
}
