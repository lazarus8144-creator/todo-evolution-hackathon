// T054 - Error boundary for task edit page

'use client';

import { useEffect } from 'react';
import Link from 'next/link';
import { Button } from '@/components/ui/button';

export default function TaskEditError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error('Task edit error:', error);
  }, [error]);

  return (
    <section className="flex flex-col items-center justify-center min-h-[400px]">
      <div className="text-center space-y-4">
        <h2 className="text-2xl font-semibold">Failed to load task</h2>
        <p className="text-muted-foreground">
          {error.message || 'The task could not be found or you do not have permission to view it.'}
        </p>
        <div className="flex gap-3 justify-center">
          <Button onClick={reset}>Try again</Button>
          <Button variant="outline" asChild>
            <Link href="/tasks">Back to tasks</Link>
          </Button>
        </div>
      </div>
    </section>
  );
}
