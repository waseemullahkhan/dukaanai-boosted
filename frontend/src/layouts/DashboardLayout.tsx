import { useState } from 'react';
import { Outlet } from 'react-router-dom';
import { Sidebar } from '@/components/layout/Sidebar';
import { Header } from '@/components/layout/Header';
import { MobileNav } from '@/components/layout/MobileNav';
import { useTheme } from '@/hooks/useTheme';
import { useBusinessProfile, useProducts } from '@/hooks/useDashboardData';
import { useAuth } from '@/contexts/AuthContext';
import type { BusinessProfile, NotificationItem } from '@/types/api';

export interface LayoutOutletContext {
  profile: BusinessProfile | null;
  profileLoading: boolean;
  theme: 'light' | 'dark';
  toggleTheme: () => void;
  setNotifications: (items: NotificationItem[]) => void;
}

export function DashboardLayout() {
  const { membership } = useAuth();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const { theme, toggleTheme } = useTheme();
  const { data: profile, loading: profileLoading } = useBusinessProfile();
  const { data: productList } = useProducts();

  const contextValue: LayoutOutletContext = {
    profile,
    profileLoading,
    theme,
    toggleTheme,
    setNotifications,
  };

  return (
    <div className="flex min-h-screen w-full bg-background text-foreground">
      {/* Desktop persistent sidebar */}
      <div className="hidden lg:fixed lg:inset-y-0 lg:left-0 lg:z-20 lg:flex lg:w-[264px]">
        <Sidebar className="w-full" userRole={membership?.role} />
      </div>

      {/* Mobile slide-over navigation */}
      <MobileNav open={mobileMenuOpen} onClose={() => setMobileMenuOpen(false)} />

      {/* Main content shell */}
      <div className="flex min-w-0 flex-1 flex-col lg:pl-[264px]">
        <Header
          onOpenMobileMenu={() => setMobileMenuOpen(true)}
          theme={theme}
          onToggleTheme={toggleTheme}
          profile={profile}
          notifications={notifications}
          products={productList?.items ?? []}
        />

        <main className="mx-auto w-full max-w-[1440px] flex-1 px-4 py-6 lg:px-6 lg:py-7">
          <Outlet context={contextValue} />
        </main>

        <footer className="border-t border-border bg-card/50 px-4 py-3 text-center text-[11px] text-muted-foreground lg:px-6">
          <span>
            DukaanBoost AI — Your AI Growth Team for Smarter Business · Phase 1 Foundation (Sample Data Only)
          </span>
        </footer>
      </div>
    </div>
  );
}
