import { createContext, useContext, useEffect, useState, useCallback } from 'react';
import api from '../api.js';

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(!!localStorage.getItem('fc_token'));

  useEffect(() => {
    if (!localStorage.getItem('fc_token')) return;
    api
      .get('/users/me')
      .then((res) => setUser(res.data.user))
      .catch(() => localStorage.removeItem('fc_token'))
      .finally(() => setLoading(false));
  }, []);

  const saveSession = ({ token, user }) => {
    localStorage.setItem('fc_token', token);
    setUser(user);
  };

  const login = async (email, password) => saveSession((await api.post('/auth/login', { email, password })).data);
  const register = async (form) => saveSession((await api.post('/auth/register', form)).data);

  const logout = useCallback(async () => {
    try {
      await api.post('/auth/logout');
    } catch {
      /* token may already be invalid; still clear locally */
    }
    localStorage.removeItem('fc_token');
    setUser(null);
  }, []);

  const replaceToken = (token) => localStorage.setItem('fc_token', token);

  return (
    <AuthContext.Provider value={{ user, setUser, loading, login, register, logout, replaceToken }}>
      {children}
    </AuthContext.Provider>
  );
}
