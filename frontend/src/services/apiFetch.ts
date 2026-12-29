import { getAuth } from 'firebase/auth';
import { getActiveBusinessId } from '@/services/api';

export async function apiFetch(input: RequestInfo | URL, init?: RequestInit): Promise<Response> {
  const auth = getAuth();
  const user = auth.currentUser;
  
  let token = null;
  if (user) {
    token = await user.getIdToken();
  }

  const headers = new Headers(init?.headers);
  if (token && !headers.has('Authorization')) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  const activeBizId = getActiveBusinessId() || (typeof window !== 'undefined' ? localStorage.getItem('dukaanboost_active_business_id') : null);
  if (activeBizId && !headers.has('X-Business-ID')) {
    headers.set('X-Business-ID', activeBizId);
  }

  const options = {
    ...init,
    headers,
  };

  return fetch(input, options);
}
