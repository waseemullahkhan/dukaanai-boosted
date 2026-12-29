import { useOutletContext } from 'react-router-dom';
import { Building2, CheckCircle2, Moon, Server, Sun, XCircle } from 'lucide-react';
import { env } from '@/config/env';
import { useApiHealth } from '@/hooks/useDashboardData';
import type { LayoutOutletContext } from '@/layouts/DashboardLayout';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

export function SettingsPage() {
  const { profile, theme, toggleTheme } = useOutletContext<LayoutOutletContext>();
  const { data: health, loading: healthLoading, error: healthError } = useApiHealth();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-foreground">Settings</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Sample business profile, appearance preferences, and local API status.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Read-only business profile from GET /api/business/profile */}
        <Card>
          <CardHeader className="flex flex-row items-start justify-between gap-2">
            <div className="flex items-center gap-2.5">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-50 text-indigo-700 dark:bg-indigo-500/15 dark:text-indigo-300">
                <Building2 className="h-4 w-4" />
              </div>
              <div>
                <CardTitle>Business Profile</CardTitle>
                <CardDescription>Loaded from GET /api/business/profile</CardDescription>
              </div>
            </div>
            <Badge variant="sample">Sample Profile</Badge>
          </CardHeader>

          <CardContent className="space-y-3 text-sm">
            {profile ? (
              <>
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <div className="rounded-lg border border-border bg-background/60 p-3">
                    <p className="text-[11px] font-medium text-muted-foreground">Business Name</p>
                    <p className="mt-0.5 font-semibold text-foreground">{profile.business_name}</p>
                  </div>
                  <div className="rounded-lg border border-border bg-background/60 p-3">
                    <p className="text-[11px] font-medium text-muted-foreground">Merchant Owner</p>
                    <p className="mt-0.5 font-semibold text-foreground">{profile.merchant_name}</p>
                  </div>
                  <div className="rounded-lg border border-border bg-background/60 p-3">
                    <p className="text-[11px] font-medium text-muted-foreground">Industry</p>
                    <p className="mt-0.5 font-medium text-foreground">{profile.industry}</p>
                  </div>
                  <div className="rounded-lg border border-border bg-background/60 p-3">
                    <p className="text-[11px] font-medium text-muted-foreground">Location</p>
                    <p className="mt-0.5 font-medium text-foreground">{profile.location}</p>
                  </div>
                  <div className="rounded-lg border border-border bg-background/60 p-3">
                    <p className="text-[11px] font-medium text-muted-foreground">Currency</p>
                    <p className="mt-0.5 font-medium text-foreground">
                      {profile.currency} ({profile.currency_symbol})
                    </p>
                  </div>
                  <div className="rounded-lg border border-border bg-background/60 p-3">
                    <p className="text-[11px] font-medium text-muted-foreground">Timezone</p>
                    <p className="mt-0.5 font-medium text-foreground">{profile.timezone}</p>
                  </div>
                </div>

                <div className="rounded-lg border border-border bg-background/60 p-3">
                  <p className="text-[11px] font-medium text-muted-foreground">Sample Growth Goals</p>
                  <ul className="mt-1.5 space-y-1 text-xs text-foreground">
                    {profile.goals.map((goal) => (
                      <li key={goal} className="flex items-start gap-2">
                        <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-violet-600" />
                        <span>{goal}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </>
            ) : (
              <p className="text-xs text-muted-foreground">
                Business profile could not be loaded from the backend API.
              </p>
            )}
          </CardContent>
        </Card>

        <div className="space-y-6">
          {/* Theme settings */}
          <Card>
            <CardHeader>
              <CardTitle>Appearance</CardTitle>
              <CardDescription>
                Light theme is the default; dark theme architecture is ready and persisted locally.
              </CardDescription>
            </CardHeader>
            <CardContent className="flex items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-secondary text-foreground">
                  {theme === 'light' ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
                </div>
                <div>
                  <p className="text-sm font-semibold text-foreground capitalize">
                    {theme} Theme Active
                  </p>
                  <p className="text-xs text-muted-foreground">
                    Stored in browser localStorage under dukaanboost-theme
                  </p>
                </div>
              </div>
              <Button variant="outline" size="sm" onClick={toggleTheme}>
                Switch to {theme === 'light' ? 'Dark' : 'Light'}
              </Button>
            </CardContent>
          </Card>

          {/* Backend Environment & Health */}
          <Card>
            <CardHeader className="flex flex-row items-start justify-between gap-2">
              <div className="flex items-center gap-2.5">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-violet-50 text-violet-700 dark:bg-violet-500/15 dark:text-violet-300">
                  <Server className="h-4 w-4" />
                </div>
                <div>
                  <CardTitle>Backend Connection</CardTitle>
                  <CardDescription>Configured via VITE_API_BASE_URL</CardDescription>
                </div>
              </div>
              {healthLoading ? (
                <Badge variant="outline">Checking...</Badge>
              ) : health ? (
                <Badge variant="success">
                  <CheckCircle2 className="h-3 w-3" />
                  Healthy
                </Badge>
              ) : (
                <Badge variant="danger">
                  <XCircle className="h-3 w-3" />
                  Unreachable
                </Badge>
              )}
            </CardHeader>

            <CardContent className="space-y-2.5 text-xs">
              <div className="flex items-center justify-between border-b border-border pb-2">
                <span className="text-muted-foreground">API Base URL</span>
                <code className="rounded bg-muted px-1.5 py-0.5 font-mono text-[11px] text-foreground">
                  {env.apiBaseUrl}
                </code>
              </div>
              <div className="flex items-center justify-between border-b border-border pb-2">
                <span className="text-muted-foreground">Service Version</span>
                <span className="font-medium text-foreground">{health?.version ?? '—'}</span>
              </div>
              <div className="flex items-center justify-between border-b border-border pb-2">
                <span className="text-muted-foreground">Data Mode</span>
                <span className="font-medium capitalize text-foreground">
                  {health?.data_mode ?? '—'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-muted-foreground">AI Engine</span>
                <Badge variant="outline">
                  Vertex AI / Mock Connected
                </Badge>
              </div>
              {healthError && (
                <p className="rounded-lg border border-rose-200 bg-rose-50/70 p-2.5 text-rose-700 dark:border-rose-500/30 dark:bg-rose-500/10 dark:text-rose-300">
                  {healthError}
                </p>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
