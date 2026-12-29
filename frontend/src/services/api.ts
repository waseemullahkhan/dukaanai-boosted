import { env } from '@/config/env';
import { getAuth } from 'firebase/auth';
import type {
  ApiErrorBody,
  ApiSuccessResponse,
  BusinessProfile,
  DashboardSummary,
  HealthStatus,
  PeriodKey,
  ProductListPayload,
  UserBusinessMembership,
} from '@/types/api';

export class ApiClientError extends Error {
  status: number;
  code: string;

  constructor(message: string, status = 0, code = 'NETWORK_ERROR') {
    super(message);
    this.name = 'ApiClientError';
    this.status = status;
    this.code = code;
  }
}

let activeBusinessId: string | null = typeof window !== 'undefined' ? localStorage.getItem('dukaanboost_active_business_id') : null;

export const getActiveBusinessId = () => activeBusinessId;

export const setActiveBusinessId = (id: string | null) => {
  activeBusinessId = id;
  if (typeof window !== 'undefined') {
    if (id) {
      localStorage.setItem('dukaanboost_active_business_id', id);
    } else {
      localStorage.removeItem('dukaanboost_active_business_id');
    }
  }
};

async function getAuthToken(): Promise<string | null> {
  const auth = getAuth();
  const user = auth.currentUser;
  if (!user) return null;
  return await user.getIdToken();
}

async function request<T>(path: string, options: RequestInit = {}, signal?: AbortSignal): Promise<ApiSuccessResponse<T>> {
  const url = `${env.apiBaseUrl}${path}`;
  const token = await getAuthToken();

  const headers: Record<string, string> = {
    Accept: 'application/json',
    ...(options.headers as Record<string, string> || {}),
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  
  if (activeBusinessId) {
    headers['X-Business-ID'] = activeBusinessId;
  }

  let response: Response;
  try {
    response = await fetch(url, {
      ...options,
      headers,
      signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') {
      throw err;
    }
    throw new ApiClientError(
      `Unable to reach the backend API at ${env.apiBaseUrl}. Ensure FastAPI is running.`,
      0,
      'NETWORK_ERROR'
    );
  }

  if (!response.ok) {
    let errorMessage = `Request failed with status ${response.status}.`;
    let errorCode = `HTTP_${response.status}`;
    try {
      const parsed = (await response.json()) as ApiErrorBody;
      if (parsed?.error?.message) {
        errorMessage = parsed.error.message;
        errorCode = parsed.error.code || errorCode;
      }
    } catch {
      // Fall back to generic status error
    }
    throw new ApiClientError(errorMessage, response.status, errorCode);
  }

  return (await response.json()) as ApiSuccessResponse<T>;
}

export const apiService = {
  getHealth(signal?: AbortSignal) {
    return request<HealthStatus>('/health', { method: 'GET' }, signal);
  },

  getMemberships(signal?: AbortSignal) {
    // Expected missing backend contract endpoint for fetching user's memberships.
    return request<UserBusinessMembership[]>('/api/auth/memberships', { method: 'GET' }, signal);
  },

  getDashboardSummary(period: PeriodKey = '30d', signal?: AbortSignal) {
    return request<DashboardSummary>(`/api/dashboard/summary?period=${encodeURIComponent(period)}`, { method: 'GET' }, signal);
  },

  getProducts(
    params?: { search?: string; category?: string; status?: string; sort?: string },
    signal?: AbortSignal
  ) {
    const query = new URLSearchParams();
    if (params?.search) query.set('search', params.search);
    if (params?.category) query.set('category', params.category);
    if (params?.status) query.set('status', params.status);
    if (params?.sort) query.set('sort', params.sort);
    const qs = query.toString();
    return request<ProductListPayload>(`/api/products${qs ? `?${qs}` : ''}`, { method: 'GET' }, signal);
  },

  getBusinessProfile(signal?: AbortSignal) {
    return request<BusinessProfile>('/api/business/profile', { method: 'GET' }, signal);
  },
};
