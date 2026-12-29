import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { ProtectedRoute } from '../components/auth/ProtectedRoute';
import * as AuthContext from '../contexts/AuthContext';

describe('ProtectedRoute', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders loading state when loading', () => {
    vi.spyOn(AuthContext, 'useAuth').mockReturnValue({
      user: null,
      loading: true,
      membership: null,
      logout: vi.fn(),
      setMembership: vi.fn(),
    });

    render(
      <MemoryRouter initialEntries={['/protected']}>
        <Routes>
          <Route element={<ProtectedRoute />}>
            <Route path="/protected" element={<div>Protected Content</div>} />
          </Route>
        </Routes>
      </MemoryRouter>
    );

    // @ts-ignore
    expect(screen.getByText(/loading auth state/i)).toBeInTheDocument();
  });

  it('redirects to login when user is not authenticated', async () => {
    vi.spyOn(AuthContext, 'useAuth').mockReturnValue({
      user: null,
      loading: false,
      membership: null,
      logout: vi.fn(),
      setMembership: vi.fn(),
    });

    render(
      <MemoryRouter initialEntries={['/protected']}>
        <Routes>
          <Route element={<ProtectedRoute />}>
            <Route path="/protected" element={<div>Protected Content</div>} />
          </Route>
          <Route path="/login" element={<div>Login Page</div>} />
        </Routes>
      </MemoryRouter>
    );

    await waitFor(() => {
      // @ts-ignore
      expect(screen.getByText(/login page/i)).toBeInTheDocument();
    });
  });

  it('redirects to select-business when user is authenticated but has no membership selected', async () => {
    vi.spyOn(AuthContext, 'useAuth').mockReturnValue({
      user: { uid: 'test-user' } as any,
      loading: false,
      membership: null,
      logout: vi.fn(),
      setMembership: vi.fn(),
    });

    render(
      <MemoryRouter initialEntries={['/protected']}>
        <Routes>
          <Route element={<ProtectedRoute />}>
            <Route path="/protected" element={<div>Protected Content</div>} />
          </Route>
          <Route path="/select-business" element={<div>Select Business Page</div>} />
        </Routes>
      </MemoryRouter>
    );

    await waitFor(() => {
      // @ts-ignore
      expect(screen.getByText(/select business page/i)).toBeInTheDocument();
    });
  });

  it('renders outlet when user is authenticated and has membership', () => {
    vi.spyOn(AuthContext, 'useAuth').mockReturnValue({
      user: { uid: 'test-user' } as any,
      loading: false,
      membership: { business_id: 'biz-001', role: 'owner' } as any,
      logout: vi.fn(),
      setMembership: vi.fn(),
    });

    render(
      <MemoryRouter initialEntries={['/protected']}>
        <Routes>
          <Route element={<ProtectedRoute />}>
            <Route path="/protected" element={<div>Protected Content</div>} />
          </Route>
        </Routes>
      </MemoryRouter>
    );

    // @ts-ignore
    expect(screen.getByText(/protected content/i)).toBeInTheDocument();
  });
});
