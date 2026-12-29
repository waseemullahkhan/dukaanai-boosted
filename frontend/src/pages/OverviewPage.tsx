import { useEffect, useState } from 'react';
import { useOutletContext } from 'react-router-dom';
import { Calendar, Sparkles } from 'lucide-react';
import { useDashboardSummary } from '@/hooks/useDashboardData';
import type { LayoutOutletContext } from '@/layouts/DashboardLayout';
import type { PeriodKey } from '@/types/api';
import { SampleDataBanner } from '@/components/common/SampleDataBanner';
import { ErrorState } from '@/components/common/ErrorState';
import { DashboardSkeleton } from '@/components/common/LoadingSkeleton';
import { KpiCard } from '@/components/dashboard/KpiCard';
import { RevenueChart } from '@/components/dashboard/RevenueChart';
import { RecentActivityCard } from '@/components/dashboard/RecentActivityCard';
import { TopProductsCard } from '@/components/dashboard/TopProductsCard';
import { AiInsightsPanel } from '@/components/dashboard/AiInsightsPanel';
import { QuickActionsCard } from '@/components/dashboard/QuickActionsCard';
import { Badge } from '@/components/ui/badge';

export function OverviewPage() {
  const [period, setPeriod] = useState<PeriodKey>('30d');
  const { profile, setNotifications } = useOutletContext<LayoutOutletContext>();
  const { data, loading, error, refetch } = useDashboardSummary(period);

  useEffect(() => {
    if (data?.sample_notifications) {
      setNotifications(data.sample_notifications);
    }
  }, [data?.sample_notifications, setNotifications]);

  const merchantFirstName = profile?.merchant_name.split(' ')[0] ?? 'there';

  return (
    <div className="space-y-6">
      {/* Welcome header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-foreground sm:text-[28px]">
              Welcome back, {merchantFirstName}
            </h1>
            <Badge variant="accent" className="text-[11px]">
              <Sparkles className="h-3 w-3" />
              Phase 3 Active
            </Badge>
          </div>
          <p className="mt-1 text-sm text-muted-foreground">
            {profile?.business_name ?? 'CraftLoom Studio (Demo Store)'} — Your AI Growth Team for Smarter Business.
          </p>
        </div>

        <div className="inline-flex items-center gap-2 rounded-lg border border-border bg-card px-3 py-1.5 text-xs font-medium text-muted-foreground shadow-sm w-fit">
          <Calendar className="h-3.5 w-3.5 text-primary" />
          <span>Reporting window: {period.toUpperCase()} (Sample)</span>
        </div>
      </div>

      {/* Prominent fictional data disclosure */}
      <SampleDataBanner />

      {/* Quick actions bar */}
      <QuickActionsCard onRefresh={refetch} refreshing={loading} />

      {/* Main dashboard content */}
      {error ? (
        <ErrorState
          title="Unable to fetch overview metrics from FastAPI"
          message={error}
          onRetry={refetch}
        />
      ) : loading && !data ? (
        <DashboardSkeleton />
      ) : data ? (
        <div className="space-y-6">
          {/* 4 KPI Summary Cards */}
          <section aria-label="Key business metrics">
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
              {data.kpis.map((metric) => (
                <KpiCard key={metric.id} metric={metric} />
              ))}
            </div>
          </section>

          {/* Chart + Recent Activity */}
          <section className="grid grid-cols-1 gap-6 xl:grid-cols-3">
            <div className="xl:col-span-2">
              <RevenueChart
                data={data.revenue_series}
                selectedPeriod={data.selected_period}
                availablePeriods={data.available_periods}
                onPeriodChange={setPeriod}
                currencySymbol={data.currency_symbol}
              />
            </div>
            <div>
              <RecentActivityCard items={data.recent_activity} />
            </div>
          </section>

          {/* Top Products + AI Growth Insights preview */}
          <section className="grid grid-cols-1 gap-6 xl:grid-cols-3">
            <div className="xl:col-span-2">
              <TopProductsCard
                products={data.top_products}
                currencySymbol={data.currency_symbol}
              />
            </div>
            <div>
              <AiInsightsPanel insights={data.sample_insights} />
            </div>
          </section>
        </div>
      ) : null}
    </div>
  );
}
