import {
  DollarSign,
  ShoppingBag,
  Package,
  TrendingUp,
  ArrowUpRight,
  ArrowDownRight,
  Minus,
} from 'lucide-react';
import { Card, CardContent } from '@/components/ui/card';
import { cn } from '@/lib/utils';
import type { KpiMetric } from '@/types/api';

interface KpiCardProps {
  metric: KpiMetric;
}

const ICON_MAP: Record<string, { icon: typeof DollarSign; bg: string; fg: string }> = {
  total_revenue: {
    icon: DollarSign,
    bg: 'bg-indigo-50 dark:bg-indigo-500/15',
    fg: 'text-indigo-700 dark:text-indigo-300',
  },
  total_orders: {
    icon: ShoppingBag,
    bg: 'bg-violet-50 dark:bg-violet-500/15',
    fg: 'text-violet-700 dark:text-violet-300',
  },
  total_products: {
    icon: Package,
    bg: 'bg-sky-50 dark:bg-sky-500/15',
    fg: 'text-sky-700 dark:text-sky-300',
  },
  estimated_profit: {
    icon: TrendingUp,
    bg: 'bg-emerald-50 dark:bg-emerald-500/15',
    fg: 'text-emerald-700 dark:text-emerald-300',
  },
};

export function KpiCard({ metric }: KpiCardProps) {
  const iconStyle = ICON_MAP[metric.id] ?? ICON_MAP.total_revenue;
  const Icon = iconStyle.icon;

  return (
    <Card className="group hover:shadow-card-hover hover:border-indigo-200/80 dark:hover:border-indigo-500/30 transition-all duration-200">
      <CardContent className="p-5">
        <div className="flex items-start justify-between gap-3">
          <div className="space-y-1">
            <p className="text-xs font-medium text-muted-foreground">{metric.label}</p>
            <p className="font-display text-2xl font-bold tracking-tight text-foreground">
              {metric.formatted_value}
            </p>
          </div>
          <div
            className={cn(
              'flex h-10 w-10 shrink-0 items-center justify-center rounded-xl transition-transform duration-200 group-hover:scale-105',
              iconStyle.bg
            )}
          >
            <Icon className={cn('h-5 w-5', iconStyle.fg)} />
          </div>
        </div>

        <div className="mt-4 flex items-center justify-between gap-2 text-xs">
          <span
            className={cn(
              'inline-flex items-center gap-1 rounded-full px-2 py-0.5 font-medium',
              metric.trend === 'up' &&
                'bg-emerald-50 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300',
              metric.trend === 'down' &&
                'bg-rose-50 text-rose-700 dark:bg-rose-500/15 dark:text-rose-300',
              metric.trend === 'neutral' && 'bg-secondary text-muted-foreground'
            )}
          >
            {metric.trend === 'up' && <ArrowUpRight className="h-3.5 w-3.5" />}
            {metric.trend === 'down' && <ArrowDownRight className="h-3.5 w-3.5" />}
            {metric.trend === 'neutral' && <Minus className="h-3.5 w-3.5" />}
            {metric.change_label}
          </span>
        </div>
        <p className="mt-2 text-[11px] text-muted-foreground">{metric.subtitle}</p>
      </CardContent>
    </Card>
  );
}
