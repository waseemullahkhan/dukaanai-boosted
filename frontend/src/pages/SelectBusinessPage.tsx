import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import { apiService } from '@/services/api';
import { UserBusinessMembership } from '@/types/api';
import { Button } from '@/components/ui/button';

export const SelectBusinessPage: React.FC = () => {
  const { user, setMembership, logout } = useAuth();
  const navigate = useNavigate();
  
  const [memberships, setMemberships] = useState<UserBusinessMembership[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user) {
      navigate('/login');
      return;
    }

    const fetchMemberships = async () => {
      try {
        const response = await apiService.getMemberships();
        const data = response.data || [];
        
        if (data.length === 1) {
          // Auto-select if exactly one
          setMembership(data[0]);
          navigate('/');
        } else {
          setMemberships(data);
        }
      } catch (err: any) {
        setError(err.message || 'Failed to load business memberships');
      } finally {
        setLoading(false);
      }
    };

    fetchMemberships();
  }, [user, navigate, setMembership]);

  const handleSelect = (m: UserBusinessMembership) => {
    setMembership(m);
    navigate('/');
  };

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="text-muted-foreground animate-pulse">Loading businesses...</div>
      </div>
    );
  }

  return (
    <div className="flex h-screen w-full items-center justify-center bg-gray-50 p-4">
      <div className="w-full max-w-lg rounded-lg border bg-white p-8 shadow-sm">
        <div className="mb-6 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">Select Business</h1>
            <p className="text-sm text-gray-500">Choose a workspace to continue</p>
          </div>
          <Button variant="outline" onClick={logout}>Sign out</Button>
        </div>

        {error ? (
          <div className="mb-4 rounded-md bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        ) : memberships.length === 0 ? (
          <div className="text-center p-8 border rounded-lg bg-gray-50">
            <h3 className="font-semibold mb-2">No businesses found</h3>
            <p className="text-sm text-gray-500 mb-4">You don't have access to any business workspaces yet.</p>
            <Button disabled>Create New Business (Not Implemented)</Button>
          </div>
        ) : (
          <div className="space-y-3">
            {memberships.map((m) => (
              <div 
                key={m.id}
                className="flex items-center justify-between p-4 border rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-colors cursor-pointer"
                onClick={() => handleSelect(m)}
              >
                <div>
                  <h3 className="font-semibold text-gray-900">{m.business.business_name}</h3>
                  <p className="text-xs text-gray-500">Role: {m.role} • Status: {m.status}</p>
                </div>
                <Button variant="secondary" size="sm">Select</Button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
