import { apiFetch } from '@/services/apiFetch';
import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Sparkles, MessageCircle } from 'lucide-react';
import { env } from '@/config/env';
import { AIStatusBadge } from '@/components/ai/AIStatusBadge';

interface Customer {
  id: string;
  name: string;
  email: string;
  segment: string;
  total_spent: number;
  orders_count: number;
}

export function CustomerEngagementPage() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [loading, setLoading] = useState(true);
  const [aiStrategy, setAiStrategy] = useState<string | null>(null);
  const [loadingAi, setLoadingAi] = useState(false);

  useEffect(() => {
    fetchCustomers();
  }, []);

  const fetchCustomers = async () => {
    try {
      setLoading(true);
      const res = await apiFetch(`${env.apiBaseUrl}/api/customers/segments`);
      const data = await res.json();
      setCustomers(data.data || []);
    } catch (error) {
      console.error('Failed to fetch customers:', error);
    } finally {
      setLoading(false);
    }
  };

  const generateStrategy = async () => {
    try {
      setLoadingAi(true);
      const res = await apiFetch(`${env.apiBaseUrl}/api/agents/task`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: "Generate a customer engagement strategy analyzing our current segments." })
      });
      const data = await res.json();
      // For immediate display, we will poll or wait for SSE, but since it's an orchestrator task we can just fetch the task directly.
      const taskId = data.data.id;
      
      // Simple poll for this demo
      let attempts = 0;
      const interval = setInterval(async () => {
        attempts++;
        const statusRes = await apiFetch(`${env.apiBaseUrl}/api/agents/task/${taskId}`);
        const statusData = await statusRes.json();
        if (statusData.data.status === 'completed') {
          clearInterval(interval);
          setAiStrategy(statusData.data.results?.agent_results?.CustomerEngagementAgent?.customer_engagement_strategy || "Strategy generated, but no text found.");
          setLoadingAi(false);
        } else if (statusData.data.status === 'failed' || attempts > 20) {
          clearInterval(interval);
          setAiStrategy("Failed to generate strategy. Please check agent logs.");
          setLoadingAi(false);
        }
      }, 2000);
      
    } catch (err) {
      console.error(err);
      setLoadingAi(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Customer Engagement</h1>
          <p className="text-muted-foreground">Audience segmentation, retention flows, and playbooks.</p>
        </div>
        <div className="flex items-center gap-4">
          <AIStatusBadge />
          <Button onClick={generateStrategy} disabled={loadingAi}>
            {loadingAi ? 'Analyzing...' : <><Sparkles className="w-4 h-4 mr-2" /> AI Engagement Strategy</>}
          </Button>
        </div>
      </div>

      {aiStrategy && (
        <Card className="border-indigo-100 dark:border-indigo-900 bg-indigo-50/50 dark:bg-indigo-900/10">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-indigo-700 dark:text-indigo-400">
              <MessageCircle className="w-5 h-5" /> AI Campaign Recommendations
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="prose dark:prose-invert max-w-none whitespace-pre-wrap text-sm">
              {aiStrategy}
            </div>
          </CardContent>
        </Card>
      )}

      {loading ? (
        <div className="py-12 text-center text-muted-foreground">Loading customers...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <Card className="col-span-1 md:col-span-3">
            <CardHeader>
              <CardTitle>Customer Directory</CardTitle>
              <CardDescription>Segmented list of your customer base.</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {customers.map((c) => (
                  <div key={c.id} className="flex justify-between items-center border p-4 rounded-lg">
                    <div>
                      <p className="font-semibold">{c.name}</p>
                      <p className="text-sm text-muted-foreground">{c.email}</p>
                    </div>
                    <div className="flex items-center gap-6 text-right">
                      <div>
                        <p className="text-xs text-muted-foreground">Total Spent</p>
                        <p className="font-medium">${c.total_spent.toFixed(2)}</p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">Orders</p>
                        <p className="font-medium">{c.orders_count}</p>
                      </div>
                      <Badge variant={c.segment === 'VIP' ? 'default' : c.segment === 'At-Risk' ? 'danger' : 'secondary'}>
                        {c.segment}
                      </Badge>
                    </div>
                  </div>
                ))}
                {customers.length === 0 && <p className="text-sm text-muted-foreground text-center py-8">No customer data found.</p>}
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}