import { apiRequest } from '../api/client';

function withQuery(params = {}) {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      query.set(key, String(value));
    }
  });
  const search = query.toString();
  return search ? `?${search}` : '';
}

export const orderService = {
  getMyOrders: (params) => apiRequest(`/orders/my-orders${withQuery(params)}`),
  getOrder: (id) => apiRequest(`/orders/${id}`),
  trackOrder: (id) => apiRequest(`/orders/${id}/track`),
  cancelOrder: (id, reason) =>
    apiRequest(`/orders/${id}/cancel`, {
      method: 'PATCH',
      body: JSON.stringify({ reason })
    }),
  updateStatus: (id, status, description) =>
    apiRequest(`/orders/${id}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status, description })
    })
};
