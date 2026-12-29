import { NavLink } from 'react-router-dom';
import { X } from 'lucide-react';
import { NAV_ITEMS, NAV_SECTIONS } from '@/config/navigation';
import { cn } from '@/lib/utils';
import { Logo } from '@/components/common/Logo';
import { Badge } from '@/components/ui/badge';

interface SidebarProps {
  onNavigate?: () => void;
  showCloseButton?: boolean;
  onClose?: () => void;
  className?: string;
  userRole?: string;
}

export function Sidebar({
  onNavigate,
  showCloseButton = false,
  onClose,
  className,
  userRole = 'owner',
}: SidebarProps) {
  return (
    <aside
      className={cn(
        'flex h-full w-[264px] flex-col border-r border-border bg-card',
        className
      )}
    >
      <div className="flex h-16 shrink-0 items-center justify-between border-b border-border px-4">
        <NavLink to="/" onClick={onNavigate} className="focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring rounded-lg">
          <Logo />
        </NavLink>
        {showCloseButton && (
          <button
            type="button"
            onClick={onClose}
            aria-label="Close navigation menu"
            className="rounded-lg p-1.5 text-muted-foreground hover:bg-secondary hover:text-foreground transition-colors"
          >
            <X className="h-4 w-4" />
          </button>
        )}
      </div>

      <nav aria-label="Main navigation" className="flex-1 overflow-y-auto px-3 py-4 space-y-5">
        {NAV_SECTIONS.map((section) => {
          let items = NAV_ITEMS.filter((item) => item.section === section.id);
          
          if (userRole === 'member') {
            // Hide settings from members
            items = items.filter(i => i.id !== 'settings');
          }

          if (items.length === 0) return null;

          return (
            <div key={section.id}>
              <p className="mb-1.5 px-2.5 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground/80">
                {section.label}
              </p>
              <ul className="space-y-0.5">
                {items.map((item) => {
                  const Icon = item.icon;
                  return (
                    <li key={item.id}>
                      <NavLink
                        to={item.path}
                        end={item.path === '/'}
                        onClick={onNavigate}
                        className={({ isActive }) =>
                          cn(
                            'group flex items-center justify-between gap-1.5 rounded-lg px-2 py-2 text-[12.5px] font-medium transition-all duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring',
                            isActive
                              ? 'bg-primary/10 text-primary dark:bg-primary/20 dark:text-indigo-200'
                              : 'text-muted-foreground hover:bg-secondary/80 hover:text-foreground'
                          )
                        }
                      >
                        {({ isActive }) => (
                          <>
                            <span className="flex items-center gap-2 min-w-0">
                              <Icon
                                className={cn(
                                  'h-4 w-4 shrink-0 transition-colors',
                                  isActive
                                    ? 'text-primary dark:text-indigo-300'
                                    : 'text-muted-foreground group-hover:text-foreground'
                                )}
                              />
                              <span className="truncate">{item.label}</span>
                            </span>
                            {item.phaseTag && (
                              <Badge
                                variant={isActive ? 'accent' : 'outline'}
                                className="shrink-0 px-1.5 py-0 text-[9px] font-medium leading-4"
                              >
                                {item.phaseTag}
                              </Badge>
                            )}
                          </>
                        )}
                      </NavLink>
                    </li>
                  );
                })}
              </ul>
            </div>
          );
        })}
      </nav>

      <div className="shrink-0 border-t border-border p-3">
        <div className="rounded-xl border border-indigo-200/70 bg-gradient-to-br from-indigo-50/90 to-violet-50/80 p-3 dark:border-indigo-500/30 dark:from-indigo-500/10 dark:to-violet-500/10">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-semibold text-indigo-950 dark:text-indigo-200">
              Phase 1 Foundation
            </span>
            <span className="inline-flex h-2 w-2 rounded-full bg-violet-500" aria-hidden="true" />
          </div>
          <p className="mt-1 text-[11px] leading-relaxed text-muted-foreground">
            UI shell + FastAPI mock REST API. AI agents are not connected yet.
          </p>
        </div>
      </div>
    </aside>
  );
}
