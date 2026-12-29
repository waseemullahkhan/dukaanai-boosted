import { apiFetch } from '@/services/apiFetch';
import { useState, useEffect } from 'react';
import { Badge } from '@/components/ui/badge';
import { Sparkles } from 'lucide-react';
import { env } from '@/config/env';

export function AIStatusBadge() {
  const [status, setStatus] = useState<{ provider: string; vertex_configured: boolean } | null>(null);

  useEffect(() => {
    apiFetch(`${env.apiBaseUrl}/api/ai/status`)
      .then(res => res.json())
      .then(data => setStatus(data.data))
      .catch(console.error);
  }, []);

  if (!status) return null;

  return (
    <div className="flex items-center gap-2">
      <Badge variant={status.provider === 'vertex' ? 'default' : 'secondary'} className="flex items-center gap-1">
        <Sparkles className="h-3 w-3" />
        {status.provider === 'vertex' ? 'Vertex AI Mode' : 'Mock AI Mode'}
      </Badge>
    </div>
  );
}
