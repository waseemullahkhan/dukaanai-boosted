import { apiFetch } from '@/services/apiFetch';
import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Megaphone, Sparkles, Copy, Check } from 'lucide-react';
import { env } from '@/config/env';
import { AIStatusBadge } from '@/components/ai/AIStatusBadge';

export function MarketingStudioPage() {
  const [formData, setFormData] = useState({ product_id: '', platform: 'Instagram', tone: 'professional' });
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);

  const generateCopy = async () => {
    try {
      setLoading(true);
      const res = await apiFetch(`${env.apiBaseUrl}/api/ai/marketing-content`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      });
      const data = await res.json();
      setResult(data.data);
    } catch (error) {
      console.error('Failed to generate copy:', error);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = () => {
    if (result) {
      navigator.clipboard.writeText(result.generated_copy);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Marketing Studio</h1>
          <p className="text-muted-foreground">AI-driven creative briefs and multi-channel social copy.</p>
        </div>
        <AIStatusBadge />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card className="col-span-1">
          <CardHeader>
            <CardTitle>Campaign Brief</CardTitle>
            <CardDescription>Configure your AI copy generation.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-medium">Product ID</label>
              <Input 
                placeholder="e.g. prod_123" 
                value={formData.product_id}
                onChange={(e) => setFormData({...formData, product_id: e.target.value})}
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">Platform</label>
              <select 
                className="flex h-10 w-full items-center justify-between rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                value={formData.platform}
                onChange={(e) => setFormData({...formData, platform: e.target.value})}
              >
                <option value="Instagram">Instagram</option>
                <option value="TikTok">TikTok</option>
                <option value="Email">Email Sequence</option>
                <option value="Facebook">Facebook Ads</option>
              </select>
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">Tone of Voice</label>
              <select 
                className="flex h-10 w-full items-center justify-between rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                value={formData.tone}
                onChange={(e) => setFormData({...formData, tone: e.target.value})}
              >
                <option value="professional">Professional</option>
                <option value="casual">Casual & Fun</option>
                <option value="urgent">Urgent & Promotional</option>
              </select>
            </div>
            <Button className="w-full mt-4" onClick={generateCopy} disabled={loading || !formData.product_id}>
              {loading ? <Sparkles className="mr-2 h-4 w-4 animate-spin" /> : <Megaphone className="mr-2 h-4 w-4" />}
              Generate Copy
            </Button>
          </CardContent>
        </Card>

        <Card className="col-span-1 md:col-span-2">
          <CardHeader>
            <CardTitle>AI Output</CardTitle>
            <CardDescription>Your ready-to-publish creative content.</CardDescription>
          </CardHeader>
          <CardContent>
            {result ? (
              <div className="space-y-6">
                <div className="p-4 bg-muted/50 rounded-lg relative">
                  <p className="text-sm whitespace-pre-wrap">{result.generated_copy}</p>
                  <Button 
                    variant="ghost" 
                    size="icon" 
                    className="absolute top-2 right-2 h-8 w-8"
                    onClick={copyToClipboard}
                  >
                    {copied ? <Check className="h-4 w-4 text-green-500" /> : <Copy className="h-4 w-4" />}
                  </Button>
                </div>
                
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <h4 className="text-sm font-semibold">Suggested Hashtags</h4>
                    <div className="flex flex-wrap gap-2">
                      {result.hashtags?.map((tag: string, idx: number) => (
                        <span key={idx} className="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold text-muted-foreground bg-background">
                          {tag}
                        </span>
                      ))}
                    </div>
                  </div>
                  <div className="space-y-2">
                    <h4 className="text-sm font-semibold">Suggested Imagery</h4>
                    <p className="text-sm text-muted-foreground italic">"{result.suggested_imagery}"</p>
                  </div>
                </div>
              </div>
            ) : (
              <div className="py-12 text-center text-muted-foreground flex flex-col items-center">
                <Sparkles className="h-12 w-12 mb-4 text-muted-foreground/50" />
                <p>Fill out the brief and click Generate to see AI magic.</p>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
