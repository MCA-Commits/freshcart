const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api';

export function getAuthToken() {
  return (
    localStorage.getItem('freshcart_token') ||
    localStorage.getItem('fc_token') ||
    localStorage.getItem('token') ||
    ''
  );
}

export function setAuthToken(token) {
  if (token) {
    localStorage.setItem('freshcart_token', token);
    localStorage.setItem('fc_token', token);
    localStorage.setItem('token', token);
  } else {
    localStorage.removeItem('freshcart_token');
    localStorage.removeItem('fc_token');
    localStorage.removeItem('token');
  }
}

export async function apiRequest(path, options = {}) {
  const token = getAuthToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {})
  };

  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers
    });
  } catch {
    throw new Error('Cannot reach backend server. Make sure FastAPI is running on port 8000.');
  }

  const rawText = await response.text().catch(() => '');
  let data = {};
  try {
    data = rawText ? JSON.parse(rawText) : {};
  } catch {
    data = {};
  }

  if (!response.ok) {
    const fallbackMessage =
      response.status >= 500 && !data.message
        ? 'Backend server unavailable or returned an error (ensure FastAPI is running on port 8000).'
        : 'Request failed';
    const error = new Error(data.message || fallbackMessage);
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
  getAddresses: () => apiRequest('/addresses'),
  createAddress: (payload) =>
    apiRequest('/addresses', {
      method: 'POST',
      body: JSON.stringify(payload)
    }),
  updateAddress: (addressId, payload) =>
    apiRequest(`/addresses/${addressId}`, {
      method: 'PUT',
      body: JSON.stringify(payload)
    }),
  setDefaultAddress: (addressId) =>
    apiRequest(`/addresses/${addressId}/default`, {
      method: 'PATCH'
    }),
  deleteAddress: (addressId) =>
    apiRequest(`/addresses/${addressId}`, {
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
  register: (name, email, password, phone = '') =>
    apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ name, email, password, phone })
    }),
  logout: () =>
    apiRequest('/auth/logout', {
      method: 'POST'
    }),
  forgotPassword: (email) =>
    apiRequest('/auth/forgot-password', {
      method: 'POST',
      body: JSON.stringify({ email })
    }),
  resetPassword: (token, password) =>
    apiRequest(`/auth/reset-password/${token}`, {
      method: 'POST',
      body: JSON.stringify({ password })
    }),
  getMe: () => apiRequest('/auth/me'),
  updateProfile: (payload) =>
    apiRequest('/users/me', {
      method: 'PUT',
      body: JSON.stringify(payload)
    }),
  changePassword: (currentPassword, newPassword) =>
    apiRequest('/users/change-password', {
      method: 'PUT',
      body: JSON.stringify({ currentPassword, newPassword })
    }),
  getProducts: (params = {}) => {
    const query = new URLSearchParams();
    if (params.q) query.set('q', params.q);
    if (params.category && params.category !== 'All') {
      query.set('category', params.category);
    }
    if (params.sort) query.set('sort', params.sort);
    const search = query.toString();
    return apiRequest(`/products${search ? `?${search}` : ''}`);
  },
  getOrders: () => apiRequest('/orders/my-orders'),
  getOrderById: (orderId) => apiRequest(`/orders/${orderId}`)
};
