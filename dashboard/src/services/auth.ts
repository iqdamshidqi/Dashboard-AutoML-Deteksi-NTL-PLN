export const AUTH_STORAGE_KEY = 'p2tl-authenticated';

export const isAuthenticated = () => {
  if (typeof window === 'undefined') return false;
  return window.localStorage.getItem(AUTH_STORAGE_KEY) === 'true';
};

export const signIn = (username: string, password: string) => {
  const valid = username.trim().toLowerCase() === 'petugas' && password === 'p2tl2025';
  if (valid && typeof window !== 'undefined') window.localStorage.setItem(AUTH_STORAGE_KEY, 'true');
  return valid;
};

export const signOut = () => {
  if (typeof window !== 'undefined') window.localStorage.removeItem(AUTH_STORAGE_KEY);
};
