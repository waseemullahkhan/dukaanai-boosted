import { apiFetch } from '@/services/apiFetch';
import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Calculator, TrendingUp, AlertCircle } from 'lucide-react';
import { env } from '@/config/env';

interface ProfitResult {
  projected_monthly_revenue: number;
  total_cost_per_unit: number;
  contribution_before_ads: number;
  contribution_margin_percent: number;
  net_profit_per_unit: number;
  net_margin_percent: number;
  break_even_roas: number;
}

export function ProfitCalculatorPage() {
  const [formData, setFormData] = useState<Record<string, string | number>>({
    selling_price: 100,
    unit_cost: 30,
    shipping_cost: 10,
    packaging_cost: 2,
    payment_fee_percent: 2.9,
    fixed_fee: 0.3,
    ad_spend_per_unit: 20,
    discount_percent: 0,
  });

  const [result, setResult] = useState<ProfitResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  const [aiRecommendation, setAiRecommendation] = useState<any>(null);
  const [loadingAi, setLoadingAi] = useState(false);

  const handleCalculate = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const payload: Record<string, number> = {};
      for (const key in formData) {
        payload[key] = formData[key] === '' ? 0 : Number(formData[key]);
      }
      
      if (payload.selling_price <= 0) {
        throw new Error('Selling price must be greater than zero.');
      }
      if (payload.selling_price > 100000) {
        throw new Error('Selling price is too high.');
      }

      const res = await apiFetch(`${env.apiBaseUrl}/api/profit/calculate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail?.[0]?.msg || err.detail || 'Calculation failed');
      }
      
      const data = await res.json();
      setResult(data.data || data); 
      setAiRecommendation(null); // Clear previous AI rec when recalculating
    } catch (err: any) {
      console.error('Failed to calculate profit:', err);
      setError(err.message || 'An error occurred during calculation.');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value === '' ? '' : Number(value) }));
  };

  const getAiRecommendation = async () => {
    try {
      setLoadingAi(true);
      const payload: Record<string, number> = {};
      for (const key in formData) {
        payload[key] = formData[key] === '' ? 0 : Number(formData[key]);
      }
      
      const res = await apiFetch(`${env.apiBaseUrl}/api/profit/recommendations`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      
      if (!res.ok) throw new Error('AI Recommendation failed');
      const data = await res.json();
      setAiRecommendation(data.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingAi(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Profit Calculator</h1>
        <p className="text-muted-foreground">Model your unit economics and break-even metrics.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Unit Economics</CardTitle>
            <CardDescription>Enter your costs and pricing to calculate margins.</CardDescription>
          </CardHeader>
          <CardContent>
            {error && (
              <div className="mb-4 p-3 bg-red-50 text-red-700 rounded flex items-center gap-2">
                <AlertCircle className="h-4 w-4" />
                <span className="text-sm font-medium">{error}</span>
              </div>
            )}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-2">
                <label className="text-sm font-medium">Selling Price ($)</label>
                <Input name="selling_price" type="number" value={formData.selling_price} onChange={handleChange} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-medium">Product Cost (COGS) ($)</label>
                <Input name="unit_cost" type="number" value={formData.unit_cost} onChange={handleChange} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-medium">Shipping Cost ($)</label>
                <Input name="shipping_cost" type="number" value={formData.shipping_cost} onChange={handleChange} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-medium">Packaging Cost ($)</label>
                <Input name="packaging_cost" type="number" value={formData.packaging_cost} onChange={handleChange} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-medium">Payment Fee (%)</label>
                <Input name="payment_fee_percent" type="number" step="0.1" value={formData.payment_fee_percent} onChange={handleChange} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-medium">Payment Fee Fixed ($)</label>
                <Input name="fixed_fee" type="number" step="0.1" value={formData.fixed_fee} onChange={handleChange} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-medium">Ad Spend (CPA) ($)</label>
                <Input name="ad_spend_per_unit" type="number" value={formData.ad_spend_per_unit} onChange={handleChange} />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-medium">Discount (%)</label>
                <Input name="discount_percent" type="number" value={formData.discount_percent} onChange={handleChange} />
              </div>
            </div>
            <div className="mt-6 flex gap-4">
              <Button onClick={handleCalculate} disabled={loading}>
                <Calculator className="mr-2 h-4 w-4" /> Calculate
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Results</CardTitle>
            <CardDescription>Your profitability breakdown.</CardDescription>
          </CardHeader>
          <CardContent>
            {result ? (
              <div className="space-y-6">
                <div>
                  <p className="text-sm text-muted-foreground mb-1">Net Profit per Unit</p>
                  <p className={`text-4xl font-bold ${result.net_profit_per_unit >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    ${result.net_profit_per_unit.toFixed(2)}
                  </p>
                </div>
                
                <div className="space-y-3">
                  <div className="flex justify-between border-b pb-2">
                    <span className="text-sm text-muted-foreground">Est. Monthly Revenue</span>
                    <span className="font-medium">${result.projected_monthly_revenue.toFixed(2)}</span>
                  </div>
                  <div className="flex justify-between border-b pb-2">
                    <span className="text-sm text-muted-foreground">Total Unit Costs</span>
                    <span className="font-medium">${result.total_cost_per_unit.toFixed(2)}</span>
                  </div>
                  <div className="flex justify-between border-b pb-2">
                    <span className="text-sm text-muted-foreground">Contribution Margin</span>
                    <span className="font-medium">{result.contribution_margin_percent.toFixed(1)}%</span>
                  </div>
                  <div className="flex justify-between border-b pb-2">
                    <span className="text-sm text-muted-foreground">Net Margin</span>
                    <span className="font-medium">{result.net_margin_percent.toFixed(1)}%</span>
                  </div>
                  <div className="flex justify-between pt-2">
                    <span className="text-sm font-medium">Break-even ROAS</span>
                    <span className="font-bold text-primary">{result.break_even_roas?.toFixed(2) || 'N/A'}x</span>
                  </div>
                </div>

                <div className="pt-4 border-t">
                  <Button variant="outline" className="w-full" onClick={getAiRecommendation} disabled={loadingAi}>
                    {loadingAi ? 'Analyzing Pricing...' : 'AI Pricing Recommendations'}
                  </Button>
                </div>

                {aiRecommendation && (
                  <div className="mt-4 p-4 bg-indigo-50 dark:bg-indigo-900/20 rounded-lg space-y-3">
                    <h4 className="font-semibold text-indigo-700 dark:text-indigo-400">Pricing Strategy</h4>
                    <p className="text-sm">{aiRecommendation.recommendation_text}</p>
                    <div className="flex justify-between text-sm font-medium">
                      <span>Current Price: ${Number(formData.selling_price).toFixed(2)}</span>
                      <span className="text-green-600">Proposed: ${aiRecommendation.proposed_selling_price.toFixed(2)}</span>
                    </div>
                    <div className="text-xs text-muted-foreground mt-2 border-t pt-2 border-indigo-200 dark:border-indigo-800">
                      <strong>Assumptions: </strong>{aiRecommendation.explanation_of_assumptions}
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div className="py-12 text-center text-muted-foreground flex flex-col items-center">
                <TrendingUp className="h-12 w-12 mb-4 text-muted-foreground/50" />
                <p>Enter your numbers and click calculate to see results.</p>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
