/// <reference types="@testing-library/jest-dom" />
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { SelectBusinessPage } from '../pages/SelectBusinessPage';
import * as AuthContext from '../contexts/AuthContext';
import { apiService } from '../services/api';

vi.mock('../services/api', () => ({
  apiService: {
    getMemberships: vi.fn(),
  },
}));

const mockNavigate = vi.fn();

vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom');
  return {
    ...actual,
    useNavigate: () => mockNavigate,
  };
});

describe('SelectBusinessPage', () => {
  const mockSetMembership = vi.fn();
  const mockLogout = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    vi.spyOn(AuthContext, 'useAuth').mockReturnValue({
      user: { uid: 'user1' } as any,
      loading: false,
      membership: null,
      logout: mockLogout,
      setMembership: mockSetMembership,
    });
  });

  it('renders loading state initially', () => {
    (apiService.getMemberships as any).mockImplementation(() => new Promise(() => {}));
    render(
      <MemoryRouter>
        <SelectBusinessPage />
      </MemoryRouter>
    );
    // @ts-ignore
    expect(screen.getByText(/Loading businesses.../i)).toBeInTheDocument();
  });

  it('redirects if user is not authenticated', async () => {
    vi.spyOn(AuthContext, 'useAuth').mockReturnValue({
      user: null,
      loading: false,
      membership: null,
      logout: mockLogout,
      setMembership: mockSetMembership,
    });

    render(
      <MemoryRouter>
        <SelectBusinessPage />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(mockNavigate).toHaveBeenCalledWith('/login');
    });
  });

  it('shows empty state when no memberships', async () => {
    (apiService.getMemberships as any).mockResolvedValue({ data: [] });

    render(
      <MemoryRouter>
        <SelectBusinessPage />
      </MemoryRouter>
    );

    await waitFor(() => {
      // @ts-ignore
      expect(screen.getByText(/No businesses found/i)).toBeInTheDocument();
    });
  });

  it('auto-selects and redirects if exactly one membership', async () => {
    const mockMembership = {
      id: '1', business_id: 'b1', role: 'admin', status: 'active',
      business: { business_name: 'Single Biz' }
    };
    (apiService.getMemberships as any).mockResolvedValue({ data: [mockMembership] });

    render(
      <MemoryRouter>
        <SelectBusinessPage />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(mockSetMembership).toHaveBeenCalledWith(mockMembership);
      expect(mockNavigate).toHaveBeenCalledWith('/');
    });
  });

  it('renders list if multiple memberships', async () => {
    const memberships = [
      { id: '1', business_id: 'b1', role: 'admin', status: 'active', business: { business_name: 'Biz A' } },
      { id: '2', business_id: 'b2', role: 'owner', status: 'active', business: { business_name: 'Biz B' } },
    ];
    (apiService.getMemberships as any).mockResolvedValue({ data: memberships });

    render(
      <MemoryRouter>
        <SelectBusinessPage />
      </MemoryRouter>
    );

    await waitFor(() => {
      // @ts-ignore
      expect(screen.getByText('Biz A')).toBeInTheDocument();
      // @ts-ignore
      expect(screen.getByText('Biz B')).toBeInTheDocument();
    });
  });

  it('selects business on click', async () => {
    const memberships = [
      { id: '1', business_id: 'b1', role: 'admin', status: 'active', business: { business_name: 'Biz A' } },
      { id: '2', business_id: 'b2', role: 'owner', status: 'active', business: { business_name: 'Biz B' } },
    ];
    (apiService.getMemberships as any).mockResolvedValue({ data: memberships });

    render(
      <MemoryRouter>
        <SelectBusinessPage />
      </MemoryRouter>
    );

    await waitFor(() => {
      // @ts-ignore
      expect(screen.getByText('Biz A')).toBeInTheDocument();
    });

    const selectButtons = screen.getAllByText('Select');
    fireEvent.click(selectButtons[1]); // select second

    expect(mockSetMembership).toHaveBeenCalledWith(memberships[1]);
    expect(mockNavigate).toHaveBeenCalledWith('/');
  });

  it('shows error message on API failure', async () => {
    (apiService.getMemberships as any).mockRejectedValue(new Error('Network error'));

    render(
      <MemoryRouter>
        <SelectBusinessPage />
      </MemoryRouter>
    );

    await waitFor(() => {
      // @ts-ignore
      expect(screen.getByText(/Network error/i)).toBeInTheDocument();
    });
  });
});
