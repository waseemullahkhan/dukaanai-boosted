import React, { useEffect } from 'react';
import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import { setActiveBusinessId } from '@/services/api';

export const ProtectedRoute: React.FC = () => {
  const { user, loading, membership } = useAuth();
  const location = useLocation();

  useEffect(() => {
    if (membership) {
      setActiveBusinessId(membership.business_id);
    } else {
      setActiveBusinessId(null);
    }
  }, [membership]);

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="text-muted-foreground animate-pulse">Loading auth state...</div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (!membership && location.pathname !== '/select-business') {
    return <Navigate to="/select-business" replace />;
  }

  return <Outlet />;
};
