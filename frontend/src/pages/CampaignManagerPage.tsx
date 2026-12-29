import { apiFetch } from '@/services/apiFetch';
import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Target } from 'lucide-react';
import { env } from '@/config/env';

interface Campaign {
  id: string;
  name: string;
  status: string;
  platform: string;
  budget: number;
  spend: number;
  revenue: number;
  roas: number;
}

export function CampaignManagerPage() {
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchCampaigns();
  }, []);

  const fetchCampaigns = async () => {
    try {
      setLoading(true);
      const res = await apiFetch(`${env.apiBaseUrl}/api/campaigns`);
      const data = await res.json();
      setCampaigns(data.data || []);
    } catch (error) {
      console.error('Failed to fetch campaigns:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Campaign Manager</h1>
        <p className="text-muted-foreground">Plan, budget, and review marketing campaigns.</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Active Campaigns</CardTitle>
          <CardDescription>Monitor your live ad spend and ROAS.</CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="py-12 text-center text-muted-foreground">Loading campaigns...</div>
          ) : campaigns.length === 0 ? (
            <div className="py-12 text-center text-muted-foreground flex flex-col items-center">
              <Target className="h-12 w-12 mb-4 text-muted-foreground/50" />
              <p>No campaigns found.</p>
            </div>
          ) : (
            <div className="border rounded-md">
              <table className="w-full text-sm text-left">
                <thead className="text-xs text-muted-foreground uppercase bg-muted/50 border-b">
                  <tr>
                    <th className="px-4 py-3 font-medium">Campaign</th>
                    <th className="px-4 py-3 font-medium">Platform</th>
                    <th className="px-4 py-3 font-medium">Status</th>
                    <th className="px-4 py-3 font-medium">Budget</th>
                    <th className="px-4 py-3 font-medium">Spend</th>
                    <th className="px-4 py-3 font-medium">Revenue</th>
                    <th className="px-4 py-3 font-medium">ROAS</th>
                  </tr>
                </thead>
                <tbody>
                  {campaigns.map((campaign) => (
                    <tr key={campaign.id} className="border-b last:border-0 hover:bg-muted/50 transition-colors">
                      <td className="px-4 py-3 font-medium">{campaign.name}</td>
                      <td className="px-4 py-3 text-muted-foreground">{campaign.platform}</td>
                      <td className="px-4 py-3">
                        <Badge variant={campaign.status === 'Active' ? 'default' : 'secondary'}>
                          {campaign.status}
                        </Badge>
                      </td>
                      <td className="px-4 py-3">${campaign.budget.toFixed(2)}</td>
                      <td className="px-4 py-3">${campaign.spend.toFixed(2)}</td>
                      <td className="px-4 py-3 text-green-600 font-medium">${campaign.revenue.toFixed(2)}</td>
                      <td className="px-4 py-3 font-bold">{campaign.roas.toFixed(2)}x</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
