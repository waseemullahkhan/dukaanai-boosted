import { Info } from 'lucide-react';
import { Badge } from '@/components/ui/badge';

export function SampleDataBanner() {
  return (
    <div
      role="status"
      aria-label="Database status notice"
      className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-indigo-200/80 bg-indigo-50/70 px-4 py-2.5 text-xs text-indigo-950 dark:border-indigo-500/30 dark:bg-indigo-500/10 dark:text-indigo-200"
    >
      <div className="flex flex-1 items-center gap-2 min-w-0">
        <Info className="h-4 w-4 shrink-0 text-indigo-600 dark:text-indigo-400" />
        <p className="leading-snug">
          <span className="font-semibold">Local SQLite Data:</span> Dashboard metrics are now backed by the local SQLite database.
        </p>
      </div>
      <Badge variant="sample" className="shrink-0">
        Phase 3 Active
      </Badge>
    </div>
  );
}
