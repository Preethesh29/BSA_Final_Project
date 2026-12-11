window.ccApi = {
  getToken() {
    return localStorage.getItem('cc_token');
  },
  getUser() {
    try {
      return JSON.parse(localStorage.getItem('cc_user') || 'null');
    } catch {
      return null;
    }
  },
  requireAuth() {
    const token = this.getToken();
    if (!token) {
      window.location.href = '/login/';
      return null;
    }
    return token;
  },
  logout() {
    localStorage.removeItem('cc_token');
    localStorage.removeItem('cc_user');
    localStorage.removeItem('cc_demo_store');
    window.location.href = '/login/';
  },
  hydrateHeader() {
    const user = this.getUser();
    if (!user) return;
    const displayName = user.first_name
      ? `${user.first_name} ${user.last_name || ''}`.trim()
      : user.username;
    const roleLabel = (user.role || 'USER').replace('_', ' ');
    document.querySelectorAll('header a[href="/student/profile/"] span[data-design-text-token="caption"], header span[data-design-text-token="caption"]').forEach(el => {
      if (el.closest('a[href="/logout/"]')) return;
      el.textContent = `${displayName} • ${roleLabel}`;
    });
  },
  async request(path, options = {}) {
    const token = this.getToken();
    const headers = Object.assign({}, options.headers || {});
    if (token) {
      headers['Authorization'] = `Token ${token}`;
    }
    if (!(options.body instanceof FormData) && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json';
    }
    const res = await fetch(`/api${path}`, { ...options, headers });
    if (res.status === 401) {
      this.logout();
      throw new Error('Unauthorized');
    }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.detail || JSON.stringify(data) || 'Request failed');
    }
    return data;
  }
};

document.addEventListener('DOMContentLoaded', () => {
  if (window.ccApi) window.ccApi.hydrateHeader();
});
