// T053 - Loading state for task edit page

import { Skeleton } from '@/components/ui/skeleton';

export default function TaskEditLoading() {
  return (
    <section className="max-w-xl">
      <Skeleton className="h-9 w-48 mb-6" />
      <div className="space-y-4">
        <div>
          <Skeleton className="h-5 w-16 mb-1" />
          <Skeleton className="h-10 w-full" />
        </div>
        <div>
          <Skeleton className="h-5 w-32 mb-1" />
          <Skeleton className="h-24 w-full" />
        </div>
        <div className="flex gap-3">
          <Skeleton className="h-10 w-28" />
          <Skeleton className="h-10 w-20" />
        </div>
      </div>
    </section>
  );
}
