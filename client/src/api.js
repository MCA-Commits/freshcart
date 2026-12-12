import axios from 'axios';

const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || '/api' });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('fc_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// If a protected call comes back 401, the session is dead: clear it and go to login.
api.interceptors.response.use(
  (res) => res,
  (err) => {
    const url = err.config?.url || '';
    const isAuthForm = url.startsWith('/auth/');
    if (err.response?.status === 401 && !isAuthForm && localStorage.getItem('fc_token')) {
      localStorage.removeItem('fc_token');
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

export const errorMessage = (err) => err.response?.data?.message || 'Something went wrong. Please try again.';
export const fieldErrors = (err) => err.response?.data?.errors || {};

export default api;
