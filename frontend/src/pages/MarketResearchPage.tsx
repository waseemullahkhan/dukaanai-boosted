import { apiFetch } from '@/services/apiFetch';
import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Search, Globe, FileText, CheckCircle, HelpCircle, Activity } from 'lucide-react';
import { AIStatusBadge } from '@/components/ai/AIStatusBadge';
import { env } from '@/config/env';

interface ResearchSource {
  title: string;
  url: string;
  timestamp: string;
}

interface MarketResearchResponse {
  summary: string;
  sources: ResearchSource[];
  evidence_classification: string;
  raw_findings: any;
  is_mock: boolean;
}

export function MarketResearchPage() {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<MarketResearchResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleResearch = async () => {
    if (!query) return;
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await apiFetch(`${env.apiBaseUrl}/api/ai/market-research`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query }),
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Research failed');
      
      setResult(data.data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getEvidenceBadge = (classification: string) => {
    switch (classification) {
      case 'VERIFIED_SOURCE':
        return <Badge className="bg-green-500"><CheckCircle className="w-3 h-3 mr-1" /> Verified Source</Badge>;
      case 'AI_ANALYSIS':
        return <Badge className="bg-blue-500"><Activity className="w-3 h-3 mr-1" /> AI Analysis</Badge>;
      case 'MOCK_DATA':
        return <Badge className="bg-orange-500"><HelpCircle className="w-3 h-3 mr-1" /> Mock Data</Badge>;
      default:
        return <Badge className="bg-gray-500"><HelpCircle className="w-3 h-3 mr-1" /> Unverified</Badge>;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Market Research Studio</h1>
          <p className="text-muted-foreground">Live market intelligence and competitor analysis.</p>
        </div>
        <AIStatusBadge />
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Research Query</CardTitle>
          <CardDescription>What market or product do you want to research?</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <Input 
              placeholder="e.g. Summer cotton fabric market in Pakistan" 
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleResearch()}
            />
            <Button onClick={handleResearch} disabled={loading || !query}>
              {loading ? 'Researching...' : <><Search className="w-4 h-4 mr-2" /> Start Research</>}
            </Button>
          </div>
          {error && <p className="text-red-500 mt-2 text-sm">{error}</p>}
        </CardContent>
      </Card>

      {result && (
        <div className="space-y-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <div>
                <CardTitle className="flex items-center gap-2">
                  <Globe className="w-5 h-5" /> Executive Summary
                </CardTitle>
              </div>
              {getEvidenceBadge(result.evidence_classification)}
            </CardHeader>
            <CardContent>
              <div className="prose dark:prose-invert max-w-none whitespace-pre-wrap">
                {result.summary}
              </div>
            </CardContent>
          </Card>

          {result.sources.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileText className="w-5 h-5" /> Research Sources
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2">
                  {result.sources.map((source, idx) => (
                    <li key={idx} className="flex flex-col text-sm border p-3 rounded bg-muted/50">
                      <a href={source.url} target="_blank" rel="noopener noreferrer" className="font-semibold text-blue-600 hover:underline">
                        {source.title || source.url}
                      </a>
                      <span className="text-xs text-muted-foreground mt-1">{source.url}</span>
                      {source.timestamp && <span className="text-xs text-muted-foreground">Retrieved: {source.timestamp}</span>}
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          )}
        </div>
      )}
    </div>
  );
}