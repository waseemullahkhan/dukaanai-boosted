import { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import {
  Bell,
  ChevronDown,
  Menu,
  Package,
  Search,
  Settings,
  User,
  ArrowUpRight,
  Moon,
  Sun,
  LogOut,
} from 'lucide-react';
import { NAV_ITEMS } from '@/config/navigation';
import { Logo } from '@/components/common/Logo';
import { ThemeToggle } from '@/components/common/ThemeToggle';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { Input } from '@/components/ui/input';
import type { ThemeMode } from '@/hooks/useTheme';
import type { BusinessProfile, NotificationItem, Product } from '@/types/api';

interface HeaderProps {
  onOpenMobileMenu: () => void;
  theme: ThemeMode;
  onToggleTheme: () => void;
  profile: BusinessProfile | null;
  notifications: NotificationItem[];
  products: Product[];
}

export function Header({
  onOpenMobileMenu,
  theme,
  onToggleTheme,
  profile,
  notifications,
  products,
}: HeaderProps) {
  const { logout } = useAuth();
  const navigate = useNavigate();
  const [query, setQuery] = useState('');
  const [searchFocused, setSearchFocused] = useState(false);
  const searchBoxRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleOutsideClick(event: MouseEvent) {
      if (searchBoxRef.current && !searchBoxRef.current.contains(event.target as Node)) {
        setSearchFocused(false);
      }
    }
    document.addEventListener('mousedown', handleOutsideClick);
    return () => document.removeEventListener('mousedown', handleOutsideClick);
  }, []);

  const searchResults = useMemo(() => {
    const trimmed = query.trim().toLowerCase();
    if (!trimmed) return { pages: [], items: [] };
    const pages = NAV_ITEMS.filter(
      (item) =>
        item.label.toLowerCase().includes(trimmed) ||
        item.description.toLowerCase().includes(trimmed)
    ).slice(0, 4);
    const items = products
      .filter(
        (p) =>
          p.name.toLowerCase().includes(trimmed) ||
          p.sku.toLowerCase().includes(trimmed) ||
          p.category.toLowerCase().includes(trimmed)
      )
      .slice(0, 4);
    return { pages, items };
  }, [query, products]);

  const unreadCount = notifications.filter((n) => !n.read).length;
  const showResults = searchFocused && query.trim().length > 0;

  return (
    <header className="sticky top-0 z-30 flex h-16 shrink-0 items-center justify-between gap-3 border-b border-border bg-card/90 px-4 backdrop-blur-md lg:px-6">
      <div className="flex items-center gap-3 min-w-0 flex-1">
        <Button
          variant="ghost"
          size="icon"
          onClick={onOpenMobileMenu}
          aria-label="Open navigation menu"
          className="lg:hidden shrink-0"
        >
          <Menu className="h-5 w-5" />
        </Button>

        <div className="lg:hidden shrink-0">
          <Logo compact />
        </div>

        <div ref={searchBoxRef} className="relative w-full max-w-md hidden sm:block">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onFocus={() => setSearchFocused(true)}
            placeholder="Search pages or sample products..."
            aria-label="Search pages or sample products"
            className="pl-9 bg-background/70"
          />

          {showResults && (
            <div className="absolute left-0 right-0 top-full z-50 mt-2 overflow-hidden rounded-xl border border-border bg-popover p-2 shadow-lg">
              {searchResults.pages.length === 0 && searchResults.items.length === 0 ? (
                <p className="px-3 py-4 text-center text-xs text-muted-foreground">
                  No pages or sample products matched “{query}”.
                </p>
              ) : (
                <div className="space-y-2">
                  {searchResults.pages.length > 0 && (
                    <div>
                      <p className="px-2 pb-1 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
                        Pages
                      </p>
                      {searchResults.pages.map((page) => {
                        const Icon = page.icon;
                        return (
                          <button
                            key={page.id}
                            type="button"
                            onClick={() => {
                              navigate(page.path);
                              setSearchFocused(false);
                              setQuery('');
                            }}
                            className="flex w-full items-center justify-between rounded-lg px-2 py-1.5 text-left text-xs hover:bg-secondary transition-colors"
                          >
                            <span className="flex items-center gap-2 font-medium text-foreground">
                              <Icon className="h-3.5 w-3.5 text-primary" />
                              {page.label}
                            </span>
                            <ArrowUpRight className="h-3.5 w-3.5 text-muted-foreground" />
                          </button>
                        );
                      })}
                    </div>
                  )}

                  {searchResults.items.length > 0 && (
                    <div>
                      <p className="px-2 pb-1 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
                        Sample Products
                      </p>
                      {searchResults.items.map((product) => (
                        <button
                          key={product.id}
                          type="button"
                          onClick={() => {
                            navigate('/product-studio');
                            setSearchFocused(false);
                            setQuery('');
                          }}
                          className="flex w-full items-center justify-between rounded-lg px-2 py-1.5 text-left text-xs hover:bg-secondary transition-colors"
                        >
                          <span className="flex items-center gap-2 min-w-0">
                            <Package className="h-3.5 w-3.5 shrink-0 text-violet-600 dark:text-violet-400" />
                            <span className="truncate font-medium text-foreground">
                              {product.name}
                            </span>
                          </span>
                          <span className="ml-2 shrink-0 text-[11px] text-muted-foreground">
                            {product.sku}
                          </span>
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      <div className="flex items-center gap-1.5 sm:gap-2 shrink-0">
        <Badge variant="sample" className="hidden md:inline-flex">
          Demo Mode
        </Badge>

        <ThemeToggle theme={theme} onToggle={onToggleTheme} />

        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button
              variant="ghost"
              size="icon"
              className="relative"
              aria-label={`Notifications (${unreadCount} unread sample alerts)`}
            >
              <Bell className="h-4 w-4" />
              {unreadCount > 0 && (
                <span className="absolute right-2 top-2 h-2 w-2 rounded-full bg-violet-600 ring-2 ring-card" />
              )}
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-80">
            <div className="flex items-center justify-between px-2.5 py-1.5">
              <span className="text-xs font-semibold text-foreground">Notifications</span>
              <Badge variant="outline" className="text-[10px] py-0">
                Sample Data
              </Badge>
            </div>
            <DropdownMenuSeparator />
            {notifications.length === 0 ? (
              <p className="px-3 py-4 text-center text-xs text-muted-foreground">
                No sample notifications available.
              </p>
            ) : (
              <div className="space-y-1">
                {notifications.map((notif) => (
                  <div
                    key={notif.id}
                    className="rounded-lg px-2.5 py-2 hover:bg-secondary/60 transition-colors"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-medium text-foreground flex items-center gap-1.5">
                        {!notif.read && (
                          <span className="h-1.5 w-1.5 rounded-full bg-violet-600 shrink-0" />
                        )}
                        {notif.title}
                      </span>
                      <span className="text-[10px] text-muted-foreground shrink-0">
                        {notif.time_label}
                      </span>
                    </div>
                    <p className="mt-0.5 text-[11px] leading-snug text-muted-foreground">
                      {notif.description}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </DropdownMenuContent>
        </DropdownMenu>

        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <button
              type="button"
              className="flex items-center gap-2 rounded-lg p-1 pr-2 text-left transition-colors hover:bg-secondary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
              aria-label="Open user profile menu"
            >
              <Avatar className="h-8 w-8">
                <AvatarFallback>{profile?.owner_initials ?? 'AT'}</AvatarFallback>
              </Avatar>
              <div className="hidden md:block leading-tight">
                <p className="text-xs font-semibold text-foreground">
                  {profile?.merchant_name ?? 'Demo Merchant'}
                </p>
                <p className="text-[10px] text-muted-foreground max-w-[180px] truncate">
                  {profile?.business_name ?? 'CraftLoom Studio'}
                </p>
              </div>
              <ChevronDown className="hidden md:block h-3.5 w-3.5 text-muted-foreground" />
            </button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-60">
            <DropdownMenuLabel className="font-normal">
              <div className="flex flex-col space-y-0.5">
                <p className="text-sm font-semibold text-foreground">
                  {profile?.merchant_name ?? 'Demo Merchant'}
                </p>
                <p className="text-xs text-muted-foreground truncate">
                  {profile?.email ?? 'demo-owner@dukaanboost.example'}
                </p>
                <Badge variant="sample" className="mt-1.5 w-fit text-[10px]">
                  {profile?.plan_label ?? 'Phase 1 Sandbox'}
                </Badge>
              </div>
            </DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={() => navigate('/settings')}>
              <User className="h-4 w-4 text-muted-foreground" />
              <span>Business Profile (Demo)</span>
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => navigate('/settings')}>
              <Settings className="h-4 w-4 text-muted-foreground" />
              <span>Settings</span>
            </DropdownMenuItem>
            <DropdownMenuItem onClick={onToggleTheme}>
              {theme === 'light' ? (
                <Moon className="h-4 w-4 text-muted-foreground" />
              ) : (
                <Sun className="h-4 w-4 text-muted-foreground" />
              )}
              <span>{theme === 'light' ? 'Enable Dark Theme' : 'Enable Light Theme'}</span>
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={logout}>
              <LogOut className="h-4 w-4 text-muted-foreground" />
              <span>Sign Out</span>
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  );
}
