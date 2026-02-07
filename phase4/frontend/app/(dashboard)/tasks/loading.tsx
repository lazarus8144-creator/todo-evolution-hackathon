// T038 - Tasks loading state (skeleton loaders for task cards)

import { Skeleton } from '@/components/ui/skeleton';

export default function TasksLoading() {
  return (
    <section>
      <Skeleton className="h-9 w-48 mb-6" />
      <div className="space-y-3">
        {[...Array(5)].map((_, i) => (
          <div key={i} className="border rounded-lg p-4">
            <div className="flex items-start gap-3">
              <Skeleton className="h-5 w-5 mt-0.5" />
              <div className="flex-1 space-y-2">
                <Skeleton className="h-5 w-3/4" />
                <Skeleton className="h-4 w-1/2" />
              </div>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
