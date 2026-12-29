import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { LoginPage } from '../pages/LoginPage';
import { signInWithEmailAndPassword } from 'firebase/auth';

describe('LoginPage', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders login form', () => {
    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );
    // @ts-ignore
    expect(screen.getByRole('heading', { name: /sign in/i })).toBeInTheDocument();
    // @ts-ignore
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument();
    // @ts-ignore
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument();
  });

  it('handles login failure', async () => {
    (signInWithEmailAndPassword as any).mockRejectedValueOnce(new Error('Invalid credentials'));

    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );

    fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'test@example.com' } });
    fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'wrongpassword' } });
    fireEvent.click(screen.getByRole('button', { name: /sign in/i }));

    await waitFor(() => {
      // @ts-ignore
      expect(screen.getByText('Invalid credentials')).toBeInTheDocument();
    });
  });

  it('handles login success', async () => {
    (signInWithEmailAndPassword as any).mockResolvedValueOnce({});

    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );

    fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'test@example.com' } });
    fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'correctpassword' } });
    fireEvent.click(screen.getByRole('button', { name: /sign in/i }));

    await waitFor(() => {
      expect(signInWithEmailAndPassword).toHaveBeenCalledWith(
        expect.anything(),
        'test@example.com',
        'correctpassword'
      );
    });
  });
});
