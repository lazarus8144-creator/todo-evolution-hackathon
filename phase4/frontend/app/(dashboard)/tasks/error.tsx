// T039 - Tasks error boundary (error message with retry button)

'use client';

import { useEffect } from 'react';
import { Button } from '@/components/ui/button';

export default function TasksError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error('Tasks error:', error);
  }, [error]);

  return (
    <section className="flex flex-col items-center justify-center min-h-[400px]">
      <div className="text-center space-y-4">
        <h2 className="text-2xl font-semibold">Failed to load tasks</h2>
        <p className="text-muted-foreground">
          {error.message || 'An unexpected error occurred. Please try again.'}
        </p>
        <Button onClick={reset}>Try again</Button>
      </div>
    </section>
  );
}
