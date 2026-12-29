import { apiFetch } from '@/services/apiFetch';
import { useState } from 'react';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { env } from '@/config/env';
import { useAuth } from '@/contexts/AuthContext';
import { getAuth } from 'firebase/auth';

export default function AgentCenterPage() {
  const { membership } = useAuth();
  const [taskId, setTaskId] = useState('');
  const [taskData, setTaskData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const checkStatus = async () => {
    if (!taskId || !membership) return;
    setLoading(true);
    try {
      const token = await getAuth().currentUser?.getIdToken();
      const res = await apiFetch(`${env.apiBaseUrl}/api/agents/task/${taskId}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'X-Business-ID': membership.business_id,
        }
      });
      const data = await res.json();
      setTaskData(data.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold tracking-tight">Agent Center</h1>
      <p className="text-muted-foreground">Monitor and control your AI specialist agents.</p>

      <Card>
        <CardHeader>
          <CardTitle>Task Monitor</CardTitle>
          <CardDescription>Track the execution of orchestrated tasks</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex gap-2">
            <Input 
              placeholder="Enter Task ID" 
              value={taskId} 
              onChange={e => setTaskId(e.target.value)} 
            />
            <Button onClick={checkStatus} disabled={loading || !taskId}>Check Status</Button>
          </div>
          
          {taskData && (
            <div className="mt-4 p-4 border rounded bg-secondary/20 space-y-2 text-sm overflow-auto max-h-[400px]">
              <p><strong>Status:</strong> {taskData.status}</p>
              <p><strong>Query:</strong> {taskData.request_query}</p>
              {taskData.plan && (
                <div>
                  <strong>Plan:</strong>
                  <pre className="text-xs">{JSON.stringify(taskData.plan, null, 2)}</pre>
                </div>
              )}
              {taskData.results && Object.keys(taskData.results).length > 0 && (
                <div>
                  <strong>Results:</strong>
                  <pre className="text-xs">{JSON.stringify(taskData.results, null, 2)}</pre>
                </div>
              )}
            </div>
          )}
        </CardContent>
      </Card>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {['ManagerAgent', 'ProductAgent', 'MarketingAgent', 'MarketResearchAgent', 'AnalyticsAgent', 'CustomerEngagementAgent'].map(agent => (
          <Card key={agent}>
            <CardHeader>
              <CardTitle>{agent}</CardTitle>
              <CardDescription>Active and standing by</CardDescription>
            </CardHeader>
          </Card>
        ))}
      </div>
    </div>
  );
}
