const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api';

export function getAuthToken() {
  return localStorage.getItem('fc_token') || localStorage.getItem('freshcart_token') || '';
}

export function setAuthToken(token) {
  if (token) {
    localStorage.setItem('fc_token', token);
  } else {
    localStorage.removeItem('fc_token');
    localStorage.removeItem('freshcart_token');
  }
}

export async function apiRequest(path, options = {}) {
  const token = getAuthToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {})
  };

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(data.message || 'Request failed');
    error.status = response.status;
    error.details = data.details || null;
    throw error;
  }

  return data;
}

export const cartApi = {
  getCart: () => apiRequest('/cart'),
  addItem: (productId, quantity = 1) =>
    apiRequest('/cart/items', {
      method: 'POST',
      body: JSON.stringify({ productId, quantity })
    }),
  updateQuantity: (productId, quantity) =>
    apiRequest(`/cart/items/${productId}`, {
      method: 'PATCH',
      body: JSON.stringify({ quantity })
    }),
  removeItem: (productId) =>
    apiRequest(`/cart/items/${productId}`, {
      method: 'DELETE'
    }),
  clearCart: () =>
    apiRequest('/cart', {
      method: 'DELETE'
    }),
  getCoupons: () => apiRequest('/cart/coupons'),
  applyCoupon: (code) =>
    apiRequest('/cart/apply-coupon', {
      method: 'POST',
      body: JSON.stringify({ code })
    }),
  removeCoupon: () =>
    apiRequest('/cart/remove-coupon', {
      method: 'DELETE'
    })
};

export const addressApi = {
  getAddresses: () => apiRequest('/users/me/addresses'),
  createAddress: (payload) =>
    apiRequest('/users/me/addresses', {
      method: 'POST',
      body: JSON.stringify(payload)
    }),
  setDefaultAddress: (addressId) =>
    apiRequest(`/users/me/addresses/${addressId}/default`, {
      method: 'PATCH'
    }),
  deleteAddress: (addressId) =>
    apiRequest(`/users/me/addresses/${addressId}`, {
      method: 'DELETE'
    })
};

export const checkoutApi = {
  getSummary: () => apiRequest('/checkout/summary'),
  placeOrder: (payload, idempotencyKey) =>
    apiRequest('/checkout/place-order', {
      method: 'POST',
      headers: idempotencyKey ? { 'Idempotency-Key': idempotencyKey } : {},
      body: JSON.stringify({ ...payload, idempotencyKey })
    })
};

export const integrationApi = {
  login: (email, password) =>
    apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    }),
  register: (payload) =>
    apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload)
    }),
  logout: () =>
    apiRequest('/auth/logout', {
      method: 'POST'
    }),
  getMe: () => apiRequest('/users/me'),
  getProducts: (params = {}) => {
    const query = new URLSearchParams();
    if (params.q) query.set('q', params.q);
    if (params.category && params.category !== 'All') query.set('category', params.category);
    if (params.sort) query.set('sort', params.sort);
    const qs = query.toString();
    return apiRequest(`/products${qs ? `?${qs}` : ''}`);
  },
  getOrders: () => apiRequest('/orders'),
  getOrderById: (orderId) => apiRequest(`/orders/${orderId}`)
};
