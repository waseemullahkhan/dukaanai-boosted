import { apiFetch } from '@/services/apiFetch';
import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  ScatterChart, Scatter, ZAxis, LineChart, Line, Legend
} from 'recharts';
import { BarChart3, TrendingUp, AlertTriangle } from 'lucide-react';
import { env } from '@/config/env';

interface AnalyticsData {
  summary: {
    total_catalog_revenue: number;
    total_units_sold: number;
    average_margin_percent: number;
    estimated_catalog_profit: number;
    inventory_value_at_cost: number;
    active_sku_count: number;
    restock_alert_count: number;
  };
  trend_series: { label: string; revenue: number; estimated_profit: number; orders: number }[];
  category_performance: { category: string; product_count: number; revenue: number; estimated_profit: number }[];
  margin_volume_points: { name: string; sku: string; units_sold: number; margin_percent: number; revenue: number; status: string }[];
  inventory_status: { label: string; count: number }[];
}

export function BusinessAnalyticsPage() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [period, setPeriod] = useState('30d');

  useEffect(() => {
    fetchAnalytics();
  }, [period]);

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      const res = await apiFetch(`${env.apiBaseUrl}/api/analytics/overview?period=${period}`);
      const result = await res.json();
      setData(result.data || result);
    } catch (error) {
      console.error('Failed to fetch analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const topProducts = data?.margin_volume_points.slice().sort((a, b) => b.revenue - a.revenue).slice(0, 5) || [];
  const underperformingProducts = data?.margin_volume_points.slice().filter(p => p.status === 'active' && p.units_sold < 10).sort((a, b) => a.units_sold - b.units_sold).slice(0, 5) || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Business Analytics</h1>
          <p className="text-muted-foreground">Advanced insights into sales, margins, and catalog health.</p>
        </div>
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium">Period:</label>
          <select 
            value={period} 
            onChange={(e) => setPeriod(e.target.value)}
            className="h-10 px-3 py-2 rounded-md border border-input bg-background text-sm"
          >
            <option value="7d">Last 7 Days</option>
            <option value="30d">Last 30 Days</option>
            <option value="6m">Last 6 Months</option>
            <option value="1y">Last Year</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="py-24 text-center text-muted-foreground">Loading analytics data...</div>
      ) : !data ? (
        <div className="py-24 text-center text-muted-foreground flex flex-col items-center">
          <BarChart3 className="h-12 w-12 mb-4 text-muted-foreground/50" />
          <p>Failed to load analytics data.</p>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <Card>
              <CardHeader className="pb-2"><CardTitle className="text-sm font-medium">Total Revenue</CardTitle></CardHeader>
              <CardContent><div className="text-2xl font-bold">${data.summary.total_catalog_revenue.toLocaleString()}</div></CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2"><CardTitle className="text-sm font-medium">Estimated Profit</CardTitle></CardHeader>
              <CardContent><div className="text-2xl font-bold">${data.summary.estimated_catalog_profit.toLocaleString()}</div></CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2"><CardTitle className="text-sm font-medium">Avg Margin</CardTitle></CardHeader>
              <CardContent><div className="text-2xl font-bold">{data.summary.average_margin_percent}%</div></CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2"><CardTitle className="text-sm font-medium">Total Units Sold</CardTitle></CardHeader>
              <CardContent><div className="text-2xl font-bold">{data.summary.total_units_sold}</div></CardContent>
            </Card>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card className="col-span-1 lg:col-span-2">
              <CardHeader>
                <CardTitle>Revenue & Profit Trends</CardTitle>
                <CardDescription>Sales velocity over the selected {period} period.</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="h-[300px] w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={data.trend_series} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="label" />
                      <YAxis yAxisId="left" />
                      <YAxis yAxisId="right" orientation="right" />
                      <Tooltip />
                      <Legend />
                      <Line yAxisId="left" type="monotone" dataKey="revenue" stroke="#3b82f6" activeDot={{ r: 8 }} name="Revenue ($)" />
                      <Line yAxisId="left" type="monotone" dataKey="estimated_profit" stroke="#10b981" name="Profit ($)" />
                      <Line yAxisId="right" type="monotone" dataKey="orders" stroke="#8b5cf6" name="Orders" />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Category Performance</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="h-[300px] w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.category_performance} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="category" />
                      <YAxis />
                      <Tooltip cursor={{ fill: 'transparent' }} />
                      <Bar dataKey="revenue" fill="#3b82f6" radius={[4, 4, 0, 0]} name="Revenue ($)" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Margin vs. Volume Analysis</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="h-[300px] w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis type="number" dataKey="margin_percent" name="Margin" unit="%" />
                      <YAxis type="number" dataKey="units_sold" name="Units Sold" />
                      <ZAxis type="number" dataKey="revenue" range={[50, 400]} name="Revenue" />
                      <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                      <Scatter name="Products" data={data.margin_volume_points} fill="#10b981" />
                    </ScatterChart>
                  </ResponsiveContainer>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2"><TrendingUp className="w-5 h-5 text-green-500" /> Best-Selling Products</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {topProducts.map((p, idx) => (
                    <div key={idx} className="flex justify-between items-center border-b pb-2 last:border-0">
                      <div>
                        <p className="font-medium text-sm">{p.name}</p>
                        <p className="text-xs text-muted-foreground">SKU: {p.sku}</p>
                      </div>
                      <div className="text-right">
                        <p className="font-bold text-sm">${p.revenue.toLocaleString()}</p>
                        <p className="text-xs text-muted-foreground">{p.units_sold} units</p>
                      </div>
                    </div>
                  ))}
                  {topProducts.length === 0 && <p className="text-sm text-muted-foreground">No sales data available.</p>}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2"><AlertTriangle className="w-5 h-5 text-orange-500" /> Underperforming Products</CardTitle>
                <CardDescription>Active products with low volume (&lt; 10 units)</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {underperformingProducts.map((p, idx) => (
                    <div key={idx} className="flex justify-between items-center border-b pb-2 last:border-0">
                      <div>
                        <p className="font-medium text-sm">{p.name}</p>
                        <p className="text-xs text-muted-foreground">Margin: {p.margin_percent}%</p>
                      </div>
                      <div className="text-right">
                        <p className="font-bold text-sm text-orange-500">{p.units_sold} units</p>
                      </div>
                    </div>
                  ))}
                  {underperformingProducts.length === 0 && <p className="text-sm text-muted-foreground">No underperforming products found.</p>}
                </div>
              </CardContent>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}