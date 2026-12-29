import { ShoppingCart, PackagePlus, AlertTriangle, Award } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import type { ActivityItem, ActivityType } from '@/types/api';

interface RecentActivityCardProps {
  items: ActivityItem[];
}

const ACTIVITY_STYLES: Record<ActivityType, { icon: typeof ShoppingCart; cls: string }> = {
  order: {
    icon: ShoppingCart,
    cls: 'bg-indigo-50 text-indigo-700 dark:bg-indigo-500/15 dark:text-indigo-300',
  },
  product: {
    icon: PackagePlus,
    cls: 'bg-sky-50 text-sky-700 dark:bg-sky-500/15 dark:text-sky-300',
  },
  inventory: {
    icon: AlertTriangle,
    cls: 'bg-amber-50 text-amber-700 dark:bg-amber-500/15 dark:text-amber-300',
  },
  milestone: {
    icon: Award,
    cls: 'bg-violet-50 text-violet-700 dark:bg-violet-500/15 dark:text-violet-300',
  },
};

export function RecentActivityCard({ items }: RecentActivityCardProps) {
  return (
    <Card className="flex h-full flex-col">
      <CardHeader className="flex flex-row items-start justify-between gap-2 pb-2">
        <div>
          <CardTitle>Recent Activity</CardTitle>
          <CardDescription className="mt-1">Latest simulated store events</CardDescription>
        </div>
        <Badge variant="outline" className="text-[10px]">
          Mock Feed
        </Badge>
      </CardHeader>

      <CardContent className="flex-1 pt-2">
        <ul className="divide-y divide-border">
          {items.map((item) => {
            const style = ACTIVITY_STYLES[item.type] ?? ACTIVITY_STYLES.order;
            const Icon = style.icon;
            return (
              <li key={item.id} className="flex items-start gap-3 py-3 first:pt-1 last:pb-1">
                <div
                  className={cn(
                    'mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg',
                    style.cls
                  )}
                >
                  <Icon className="h-4 w-4" />
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-start justify-between gap-2">
                    <p className="text-[13px] font-medium leading-snug text-foreground">
                      {item.title}
                    </p>
                    {item.amount_label && (
                      <span className="shrink-0 text-xs font-semibold text-emerald-600 dark:text-emerald-400">
                        {item.amount_label}
                      </span>
                    )}
                  </div>
                  <p className="mt-0.5 text-xs text-muted-foreground leading-snug">
                    {item.description}
                  </p>
                  <p className="mt-1 text-[10px] text-muted-foreground/80">
                    {item.timestamp_label}
                  </p>
                </div>
              </li>
            );
          })}
        </ul>
      </CardContent>
    </Card>
  );
}
