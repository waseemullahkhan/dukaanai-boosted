import { useState } from 'react';
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { cn, formatCurrency } from '@/lib/utils';
import type { PeriodKey, RevenuePoint } from '@/types/api';

interface RevenueChartProps {
  data: RevenuePoint[];
  selectedPeriod: PeriodKey;
  availablePeriods: PeriodKey[];
  onPeriodChange: (period: PeriodKey) => void;
  currencySymbol?: string;
}

const PERIOD_LABELS: Record<PeriodKey, string> = {
  '7d': '7D',
  '30d': '30D',
  '6m': '6M',
  '1y': '1Y',
};

export function RevenueChart({
  data,
  selectedPeriod,
  availablePeriods,
  onPeriodChange,
  currencySymbol = '$',
}: RevenueChartProps) {
  const [showProfit, setShowProfit] = useState(true);

  return (
    <Card className="flex h-full flex-col">
      <CardHeader className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between pb-2">
        <div>
          <div className="flex items-center gap-2">
            <CardTitle>Revenue Overview</CardTitle>
            <Badge variant="sample" className="text-[10px] py-0">
              Sample Series
            </Badge>
          </div>
          <CardDescription className="mt-1">
            Simulated revenue and estimated profit trends across selected period
          </CardDescription>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setShowProfit((prev) => !prev)}
            className={cn(
              'inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-[11px] font-medium transition-colors',
              showProfit
                ? 'border-violet-200 bg-violet-50 text-violet-700 dark:border-violet-500/30 dark:bg-violet-500/15 dark:text-violet-300'
                : 'border-border bg-card text-muted-foreground hover:text-foreground'
            )}
          >
            <span
              className={cn(
                'h-2 w-2 rounded-full',
                showProfit ? 'bg-violet-600' : 'bg-muted-foreground/40'
              )}
            />
            Est. Profit
          </button>

          <div
            role="group"
            aria-label="Select chart period"
            className="inline-flex rounded-lg border border-border bg-muted/60 p-0.5"
          >
            {availablePeriods.map((period) => (
              <button
                key={period}
                type="button"
                onClick={() => onPeriodChange(period)}
                className={cn(
                  'rounded-md px-2.5 py-1 text-[11px] font-semibold transition-all',
                  selectedPeriod === period
                    ? 'bg-card text-foreground shadow-sm'
                    : 'text-muted-foreground hover:text-foreground'
                )}
              >
                {PERIOD_LABELS[period]}
              </button>
            ))}
          </div>
        </div>
      </CardHeader>

      <CardContent className="flex flex-1 flex-col pt-2">
        <div className="min-h-[300px] w-full flex-1">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data} margin={{ top: 10, right: 10, left: -8, bottom: 0 }}>
              <defs>
                <linearGradient id="revenueFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#4338CA" stopOpacity={0.22} />
                  <stop offset="95%" stopColor="#4338CA" stopOpacity={0.01} />
                </linearGradient>
                <linearGradient id="profitFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#7C3AED" stopOpacity={0.18} />
                  <stop offset="95%" stopColor="#7C3AED" stopOpacity={0.01} />
                </linearGradient>
              </defs>
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
                stroke="hsl(var(--border))"
              />
              <XAxis
                dataKey="label"
                axisLine={false}
                tickLine={false}
                tick={{ fill: 'hsl(var(--muted-foreground))', fontSize: 12 }}
                dy={6}
              />
              <YAxis
                axisLine={false}
                tickLine={false}
                tick={{ fill: 'hsl(var(--muted-foreground))', fontSize: 11 }}
                tickFormatter={(val: number) =>
                  val >= 1000 ? `${currencySymbol}${(val / 1000).toFixed(0)}k` : `${currencySymbol}${val}`
                }
              />
              <Tooltip
                cursor={{ stroke: 'hsl(var(--border))', strokeDasharray: '4 4' }}
                contentStyle={{
                  backgroundColor: 'hsl(var(--popover))',
                  borderColor: 'hsl(var(--border))',
                  borderRadius: '10px',
                  boxShadow: '0 8px 24px -4px rgb(15 23 42 / 0.12)',
                  fontSize: '12px',
                  color: 'hsl(var(--popover-foreground))',
                }}
                formatter={(value: number, name: string) => [
                  formatCurrency(value, currencySymbol),
                  name === 'revenue' ? 'Revenue (Sample)' : 'Est. Profit (Sample)',
                ]}
              />
              <Area
                type="monotone"
                dataKey="revenue"
                stroke="#4338CA"
                strokeWidth={2.4}
                fill="url(#revenueFill)"
                activeDot={{ r: 5, fill: '#4338CA', strokeWidth: 2, stroke: '#FFFFFF' }}
              />
              {showProfit && (
                <Area
                  type="monotone"
                  dataKey="estimated_profit"
                  stroke="#7C3AED"
                  strokeWidth={2}
                  strokeDasharray="5 4"
                  fill="url(#profitFill)"
                  activeDot={{ r: 4.5, fill: '#7C3AED', strokeWidth: 2, stroke: '#FFFFFF' }}
                />
              )}
            </AreaChart>
          </ResponsiveContainer>
        </div>

        <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-border pt-3 text-[11px] text-muted-foreground">
          <div className="flex items-center gap-4">
            <span className="inline-flex items-center gap-1.5">
              <span className="h-2.5 w-2.5 rounded-full bg-indigo-700" />
              Revenue
            </span>
            {showProfit && (
              <span className="inline-flex items-center gap-1.5">
                <span className="h-2.5 w-2.5 rounded-full bg-violet-600" />
                Estimated Profit
              </span>
            )}
          </div>
          <span>Fictional values for UI foundation verification</span>
        </div>
      </CardContent>
    </Card>
  );
}
