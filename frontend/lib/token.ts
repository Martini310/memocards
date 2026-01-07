// lib/token.ts
// Simple token storage with in-memory primary store and localStorage fallback

const ACCESS_KEY = 'mc_access';
const REFRESH_KEY = 'mc_refresh';

let inMemoryAccessToken: string | null = null;
let inMemoryRefreshToken: string | null = null;

export const tokenStore = {
  getAccessToken(): string | null {
    return inMemoryAccessToken ?? (typeof window !== 'undefined' ? localStorage.getItem(ACCESS_KEY) : null);
  },
  setAccessToken(token: string | null) {
    inMemoryAccessToken = token;
    if (typeof window !== 'undefined') {
      if (token) localStorage.setItem(ACCESS_KEY, token);
      else localStorage.removeItem(ACCESS_KEY);
    }
  },
  getRefreshToken(): string | null {
    return inMemoryRefreshToken ?? (typeof window !== 'undefined' ? localStorage.getItem(REFRESH_KEY) : null);
  },
  setRefreshToken(token: string | null) {
    inMemoryRefreshToken = token;
    if (typeof window !== 'undefined') {
      if (token) localStorage.setItem(REFRESH_KEY, token);
      else localStorage.removeItem(REFRESH_KEY);
    }
  },
  clear() {
    inMemoryAccessToken = null;
    inMemoryRefreshToken = null;
    if (typeof window !== 'undefined') {
      localStorage.removeItem(ACCESS_KEY);
      localStorage.removeItem(REFRESH_KEY);
    }
  }
};

export default tokenStore;
