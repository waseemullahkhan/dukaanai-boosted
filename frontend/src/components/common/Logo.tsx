import { cn } from '@/lib/utils';

interface LogoProps {
  compact?: boolean;
  className?: string;
}

export function Logo({ compact = false, className }: LogoProps) {
  return (
    <div className={cn('flex items-center gap-2.5 select-none', className)}>
      <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-800 via-indigo-600 to-violet-600 shadow-sm">
        <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" aria-hidden="true">
          <path
            d="M4.5 16.5L9.5 11.5L13 15L19.5 7.5"
            stroke="#FFFFFF"
            strokeWidth="2.3"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d="M15.5 7.5H19.5V11.5"
            stroke="#FFFFFF"
            strokeWidth="2.3"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <circle cx="5.5" cy="6.5" r="1.5" fill="#DDD6FE" />
        </svg>
      </div>
      {!compact && (
        <div className="min-w-0 leading-tight">
          <div className="flex items-center gap-1 font-display text-[15px] font-bold tracking-tight text-foreground">
            <span>DukaanBoost</span>
            <span className="bg-gradient-to-r from-indigo-700 to-violet-600 bg-clip-text text-transparent dark:from-indigo-400 dark:to-violet-400">
              AI
            </span>
          </div>
          <p className="truncate text-[10px] font-medium text-muted-foreground">
            Your AI Growth Team
          </p>
        </div>
      )}
    </div>
  );
}
