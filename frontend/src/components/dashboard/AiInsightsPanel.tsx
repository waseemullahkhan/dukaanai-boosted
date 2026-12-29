import { Sparkles, ArrowRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import type { InsightImpact, SampleInsight } from '@/types/api';

interface AiInsightsPanelProps {
  insights: SampleInsight[];
}

const IMPACT_VARIANT: Record<InsightImpact, 'accent' | 'warning' | 'secondary'> = {
  high: 'accent',
  medium: 'warning',
  low: 'secondary',
};

const AREA_ROUTE: Record<string, string> = {
  'Marketing Studio': '/marketing-studio',
  'Product AI Studio': '/product-studio',
  'AI Growth Planner': '/growth-planner',
};

export function AiInsightsPanel({ insights }: AiInsightsPanelProps) {
  const navigate = useNavigate();

  return (
    <Card className="flex h-full flex-col border-violet-200/80 bg-gradient-to-b from-violet-50/50 via-card to-card dark:border-violet-500/30 dark:from-violet-500/10">
      <CardHeader className="pb-2">
        <div className="flex items-start justify-between gap-2">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-gradient-to-br from-indigo-700 to-violet-600 text-white shadow-sm">
              <Sparkles className="h-4 w-4" />
            </div>
            <div>
              <CardTitle>AI Growth Insights</CardTitle>
              <CardDescription className="mt-0.5">Automated business intelligence</CardDescription>
            </div>
          </div>
        </div>

      </CardHeader>

      <CardContent className="flex-1 space-y-3 pt-2">
        {insights.map((insight) => {
          const targetRoute = AREA_ROUTE[insight.suggested_area] ?? '/agent-center';
          return (
            <div
              key={insight.id}
              className="rounded-xl border border-border bg-card p-3.5 transition-all hover:border-violet-300 dark:hover:border-violet-500/40"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-[10px] font-semibold uppercase tracking-wider text-indigo-700 dark:text-indigo-300">
                  {insight.category}
                </span>
                <Badge variant={IMPACT_VARIANT[insight.impact]} className="text-[10px] py-0 capitalize">
                  {insight.impact} impact
                </Badge>
              </div>
              <h4 className="mt-1.5 text-[13px] font-semibold leading-snug text-foreground">
                {insight.title}
              </h4>
              <p className="mt-1 text-xs leading-relaxed text-muted-foreground">
                {insight.summary}
              </p>
              <button
                type="button"
                onClick={() => navigate(targetRoute)}
                className="mt-2.5 inline-flex items-center gap-1 text-[11px] font-semibold text-primary hover:text-accent transition-colors"
              >
                Go to {insight.suggested_area}
                <ArrowRight className="h-3 w-3" />
              </button>
            </div>
          );
        })}
      </CardContent>
    </Card>
  );
}
