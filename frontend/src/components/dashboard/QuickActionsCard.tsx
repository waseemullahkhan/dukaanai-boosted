import { Calculator, Compass, Globe, Sparkles, RefreshCw } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

interface QuickActionsCardProps {
  onRefresh: () => void;
  refreshing?: boolean;
}

export function QuickActionsCard({ onRefresh, refreshing = false }: QuickActionsCardProps) {
  const navigate = useNavigate();

  const actions = [
    {
      label: 'Profit Calculator',
      description: 'Active (Phase 2)',
      icon: Calculator,
      path: '/profit-calculator',
    },
    {
      label: 'Product AI Studio',
      description: 'Vertex AI Enabled',
      icon: Sparkles,
      path: '/product-studio',
    },
    {
      label: 'Market Research',
      description: 'Planned for Phase 4',
      icon: Globe,
      path: '/market-research',
    },
    {
      label: 'AI Growth Planner',
      description: 'Vertex AI Enabled',
      icon: Compass,
      path: '/growth-planner',
    },
  ];

  return (
    <Card>
      <CardHeader className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between pb-3">
        <div>
          <CardTitle>Quick Actions</CardTitle>
          <CardDescription className="mt-0.5">
            Jump to modules or refresh dashboard metrics
          </CardDescription>
        </div>
        <Button variant="outline" size="sm" onClick={onRefresh} disabled={refreshing}>
          <RefreshCw className={`h-3.5 w-3.5 ${refreshing ? 'animate-spin' : ''}`} />
          Refresh Dashboard Data
        </Button>
      </CardHeader>

      <CardContent className="pt-0">
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {actions.map((action) => {
            const Icon = action.icon;
            return (
              <button
                key={action.path}
                type="button"
                onClick={() => navigate(action.path)}
                className="group flex items-center gap-3 rounded-xl border border-border bg-background/60 p-3.5 text-left transition-all duration-150 hover:border-indigo-300 hover:bg-indigo-50/50 dark:hover:border-indigo-500/40 dark:hover:bg-indigo-500/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
              >
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-card border border-border text-primary shadow-sm group-hover:bg-primary group-hover:text-primary-foreground transition-colors">
                  <Icon className="h-4 w-4" />
                </div>
                <div className="min-w-0">
                  <p className="truncate text-[13px] font-semibold text-foreground">
                    {action.label}
                  </p>
                  <p className="text-[11px] text-muted-foreground">{action.description}</p>
                </div>
              </button>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}
