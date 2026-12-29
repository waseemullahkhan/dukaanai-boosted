import { ArrowLeft, CheckCircle2, Clock, Construction } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import type { NavItemConfig } from '@/config/navigation';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

interface PlaceholderPageProps {
  item: NavItemConfig;
}

export function PlaceholderPage({ item }: PlaceholderPageProps) {
  const navigate = useNavigate();
  const Icon = item.icon;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-start gap-3">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-700 to-violet-600 text-white shadow-sm">
            <Icon className="h-5 w-5" />
          </div>
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="text-2xl font-bold tracking-tight text-foreground">{item.label}</h1>
              <Badge variant="accent">
                <Clock className="h-3 w-3" />
                {item.targetPhase ?? 'Future Phase'}
              </Badge>
            </div>
            <p className="mt-1 text-sm text-muted-foreground">{item.description}</p>
          </div>
        </div>

        <Button variant="outline" size="sm" onClick={() => navigate('/')} className="w-fit">
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Overview
        </Button>
      </div>

      {/* Honest status banner */}
      <Card className="border-amber-200/80 bg-amber-50/50 dark:border-amber-500/30 dark:bg-amber-500/10">
        <CardContent className="flex items-start gap-3 p-4">
          <Construction className="mt-0.5 h-5 w-5 shrink-0 text-amber-600 dark:text-amber-400" />
          <div>
            <h2 className="text-sm font-semibold text-foreground">
              Placeholder Layout — Not Yet Implemented
            </h2>
            <p className="mt-0.5 text-xs leading-relaxed text-muted-foreground">
              This route is part of the Phase 3 navigation shell. Business logic, database persistence, external integrations, and AI workflows are intentionally deferred until later approved phases.
            </p>
          </div>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Planned Capabilities</CardTitle>
            <CardDescription>
              Proposed scope for future development — subject to your approval
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 pt-1">
            {(item.plannedCapabilities ?? []).map((capability) => (
              <div
                key={capability}
                className="flex items-start gap-3 rounded-xl border border-border bg-background/60 p-3.5"
              >
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-indigo-600 dark:text-indigo-400" />
                <span className="text-sm text-foreground">{capability}</span>
              </div>
            ))}
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-b from-indigo-50/60 to-card dark:from-indigo-500/10">
          <CardHeader>
            <CardTitle>Phase 3 Status</CardTitle>
            <CardDescription>Current delivery snapshot</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4 text-xs">
            <div className="flex items-center justify-between border-b border-border pb-2.5">
              <span className="text-muted-foreground">Route & Sidebar Navigation</span>
              <Badge variant="success">Ready</Badge>
            </div>
            <div className="flex items-center justify-between border-b border-border pb-2.5">
              <span className="text-muted-foreground">Interactive Feature Logic</span>
              <Badge variant="outline">In Progress</Badge>
            </div>
            <div className="flex items-center justify-between border-b border-border pb-2.5">
              <span className="text-muted-foreground">AI Agents / Vertex AI</span>
              <Badge variant="outline">Connected</Badge>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground">External Store Sync</span>
              <Badge variant="outline">Connected</Badge>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
