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
