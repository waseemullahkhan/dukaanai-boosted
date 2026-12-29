import { useCallback, useEffect, useState } from 'react';
import { apiService } from '@/services/api';
import type {
  BusinessProfile,
  DashboardSummary,
  HealthStatus,
  PeriodKey,
  ProductListPayload,
} from '@/types/api';

interface AsyncState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

export function useDashboardSummary(period: PeriodKey) {
  const [state, setState] = useState<AsyncState<DashboardSummary>>({
    data: null,
    loading: true,
    error: null,
  });
  const [reloadTick, setReloadTick] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    setState((prev) => ({ ...prev, loading: true, error: null }));

    apiService
      .getDashboardSummary(period, controller.signal)
      .then((res) => {
        setState({ data: res.data, loading: false, error: null });
      })
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === 'AbortError') return;
        const message = err instanceof Error ? err.message : 'Failed to load dashboard data.';
        setState({ data: null, loading: false, error: message });
      });

    return () => controller.abort();
  }, [period, reloadTick]);

  const refetch = useCallback(() => setReloadTick((t) => t + 1), []);
  return { ...state, refetch };
}

export function useBusinessProfile() {
  const [state, setState] = useState<AsyncState<BusinessProfile>>({
    data: null,
    loading: true,
    error: null,
  });

  useEffect(() => {
    const controller = new AbortController();
    apiService
      .getBusinessProfile(controller.signal)
      .then((res) => setState({ data: res.data, loading: false, error: null }))
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === 'AbortError') return;
        const message = err instanceof Error ? err.message : 'Failed to load profile.';
        setState({ data: null, loading: false, error: message });
      });
    return () => controller.abort();
  }, []);

  return state;
}

export function useProducts() {
  const [state, setState] = useState<AsyncState<ProductListPayload>>({
    data: null,
    loading: true,
    error: null,
  });

  useEffect(() => {
    const controller = new AbortController();
    apiService
      .getProducts(undefined, controller.signal)
      .then((res) => setState({ data: res.data, loading: false, error: null }))
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === 'AbortError') return;
        const message = err instanceof Error ? err.message : 'Failed to load products.';
        setState({ data: null, loading: false, error: message });
      });
    return () => controller.abort();
  }, []);

  return state;
}

export function useApiHealth() {
  const [state, setState] = useState<AsyncState<HealthStatus>>({
    data: null,
    loading: true,
    error: null,
  });

  useEffect(() => {
    const controller = new AbortController();
    apiService
      .getHealth(controller.signal)
      .then((res) => setState({ data: res.data, loading: false, error: null }))
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === 'AbortError') return;
        const message = err instanceof Error ? err.message : 'Health check failed.';
        setState({ data: null, loading: false, error: message });
      });
    return () => controller.abort();
  }, []);

  return state;
}
