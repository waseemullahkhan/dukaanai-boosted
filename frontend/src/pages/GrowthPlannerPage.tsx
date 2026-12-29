import { apiFetch } from '@/services/apiFetch';
import { useState, useEffect, useRef } from 'react';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { env } from '@/config/env';
import ReactMarkdown from 'react-markdown';
import { Loader2 } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import { getAuth } from 'firebase/auth';

export function GrowthPlannerPage() {
  const { membership } = useAuth();
  const [query, setQuery] = useState('Create a complete summer growth strategy for my Premium Cotton Fabric business in Pakistan.');
  const [taskId, setTaskId] = useState<string | null>(null);
  const [taskState, setTaskState] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const abortControllerRef = useRef<AbortController | null>(null);

  const startPlan = async () => {
    if (!query || !membership) return;
    setLoading(true);
    setTaskId(null);
    setTaskState(null);
    try {
      const token = await getAuth().currentUser?.getIdToken();
      const res = await apiFetch(`${env.apiBaseUrl}/api/agents/task`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
          'X-Business-ID': membership.business_id,
        },
        body: JSON.stringify({ query }),
      });
      const data = await res.json();
      if (data.success && data.data?.id) {
        setTaskId(data.data.id);
      } else {
        setLoading(false);
      }
    } catch (err) {
      console.error(err);
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!taskId || !membership) return;
    
    let isMounted = true;
    abortControllerRef.current = new AbortController();
    
    const connectStream = async () => {
      try {
        const token = await getAuth().currentUser?.getIdToken();
        const response = await apiFetch(`${env.apiBaseUrl}/api/agents/task/${taskId}/stream`, {
          headers: {
            'Authorization': `Bearer ${token}`,
            'X-Business-ID': membership.business_id,
          },
          signal: abortControllerRef.current?.signal
        });
        
        if (!response.ok) {
           throw new Error('Stream connection failed');
        }
        
        const reader = response.body?.getReader();
        const decoder = new TextDecoder();
        
        if (!reader) return;
        
        let buffer = '';
        while (isMounted) {
          const { value, done } = await reader.read();
          if (done) break;
          
          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          
          // Keep the last partial line in the buffer
          buffer = lines.pop() || '';
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const dataStr = line.substring(6);
              try {
                const data = JSON.parse(dataStr);
                setTaskState(data);
                if (['completed', 'failed', 'cancelled'].includes(data.status)) {
                  setLoading(false);
                  abortControllerRef.current?.abort();
                  return;
                }
              } catch (e) {
                console.error("Failed to parse SSE JSON", e);
              }
            }
          }
        }
      } catch (err: any) {
        if (err.name !== 'AbortError') {
          console.error(err);
          setLoading(false);
        }
      }
    };
    
    connectStream();

    return () => {
      isMounted = false;
      abortControllerRef.current?.abort();
    };
  }, [taskId, membership]);

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      <h1 className="text-3xl font-bold tracking-tight">AI Growth Planner</h1>
      <p className="text-muted-foreground">Orchestrate a team of AI specialists to build your growth strategy.</p>

      <Card>
        <CardHeader>
          <CardTitle>What are your goals?</CardTitle>
          <CardDescription>Tell the Manager Agent what you want to achieve.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <Textarea 
            rows={3} 
            value={query} 
            onChange={e => setQuery(e.target.value)} 
            placeholder="e.g. Create a growth strategy..."
          />
          <Button onClick={startPlan} disabled={loading || !query || !membership}>
            {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
            {loading ? 'Orchestrating Agents...' : 'Generate Growth Plan'}
          </Button>
        </CardContent>
      </Card>

      {taskState && (
        <Card>
          <CardHeader>
            <CardTitle>Execution Status: <span className="uppercase text-primary">{taskState.status}</span></CardTitle>
          </CardHeader>
          <CardContent>
            {taskState.status === 'running' || taskState.status === 'planning' ? (
              <div className="flex items-center space-x-2 text-muted-foreground">
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>The specialist agents are working on your request...</span>
              </div>
            ) : null}

            {taskState.status === 'completed' && taskState.results?.final_report && (
              <div className="mt-6 prose dark:prose-invert max-w-none">
                <ReactMarkdown>{taskState.results.final_report}</ReactMarkdown>
              </div>
            )}
            
            {taskState.status === 'failed' && (
              <div className="text-destructive font-semibold">
                Task failed. Please check the Agent Center for error logs.
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
