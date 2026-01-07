'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';
import { api, type User } from '@/lib/api';
import tokenStore from '@/lib/token';
import { setCookie, removeCookie } from '@/lib/cookies';

interface AuthContextType {
  user: User | null;
  loading: boolean;
  error: string | null;
  login: (email: string, password: string) => Promise<User>;
  register: (
    email: string,
    password: string,
    name: string,
    language?: string
  ) => Promise<User>;
  logout: () => void;
  updateUser: (data: Partial<User>) => Promise<User>;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | null>(null);

export const AuthProvider = ({ children }: { children: React.ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const initAuth = async () => {
      // Prefer tokenStore (in-memory) with localStorage fallback
      const token = tokenStore.getAccessToken();
      const storedUser = typeof window !== 'undefined' ? localStorage.getItem('user') : null;

      if (token && storedUser) {
        try {
          setUser(JSON.parse(storedUser));
          // Verify token is still valid
          const userData = await api.getMe();
          setUser(userData);
          localStorage.setItem('user', JSON.stringify(userData));
        } catch (err) {
          tokenStore.clear();
          removeCookie('mc_access');
          removeCookie('mc_refresh');
          localStorage.removeItem('user');
          setUser(null);
        }
      }

      setLoading(false);
    };
    initAuth();
  }, []);

  const login = async (email: string, password: string): Promise<User> => {
    setError(null);
    try {
      const response = await api.login({ email, password });

      // Persist tokens in tokenStore + cookies (middleware/readability)
      tokenStore.setAccessToken(response.access_token);
      tokenStore.setRefreshToken(response.refresh_token ?? null);
      if (response.access_token) setCookie('mc_access', response.access_token);
      if (response.refresh_token) setCookie('mc_refresh', response.refresh_token);

      localStorage.setItem('user', JSON.stringify(response.user));
      setUser(response.user);
      return response.user;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Login failed';
      setError(errorMessage);
      throw err;
    }
  };

  const register = async (
    email: string,
    password: string,
    name: string,
    language = 'en'
  ): Promise<User> => {
    setError(null);
    try {
      const response = await api.register({
        email,
        password,
        name,
        language_preference: language,
      });

      tokenStore.setAccessToken(response.access_token);
      tokenStore.setRefreshToken(response.refresh_token ?? null);
      if (response.access_token) setCookie('mc_access', response.access_token);
      if (response.refresh_token) setCookie('mc_refresh', response.refresh_token);

      localStorage.setItem('user', JSON.stringify(response.user));
      setUser(response.user);
      return response.user;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Registration failed';
      setError(errorMessage);
      throw err;
    }
  };

  const logout = async () => {
    const refreshToken = tokenStore.getRefreshToken();
    if (refreshToken) {
      await api.logout(refreshToken);
    }

    tokenStore.clear();
    removeCookie('mc_access');
    removeCookie('mc_refresh');
    localStorage.removeItem('user');
    setUser(null);
  };

  const updateUser = async (data: Partial<User>): Promise<User> => {
    try {
      const userData = await api.updateMe(data);
      setUser(userData);
      localStorage.setItem('user', JSON.stringify(userData));
      return userData;
    } catch (err) {
      const errorMessage =
        err instanceof Error ? err.message : 'Update failed';
      setError(errorMessage);
      throw err;
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        error,
        login,
        register,
        logout,
        updateUser,
        isAuthenticated: !!user,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

