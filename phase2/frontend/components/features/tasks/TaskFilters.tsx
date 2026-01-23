// Polished TaskFilters with stunning design

'use client';

import { useRouter, useSearchParams } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { ListTodo, CheckCircle2, Circle, Layers } from 'lucide-react';

type FilterType = 'all' | 'active' | 'completed';

interface TaskFiltersProps {
  currentFilter: string;
  counts: {
    all: number;
    active: number;
    completed: number;
  };
}

export default function TaskFilters({ currentFilter, counts }: TaskFiltersProps) {
  const router = useRouter();
  const searchParams = useSearchParams();

  const handleFilterChange = (filter: FilterType) => {
    const params = new URLSearchParams(searchParams.toString());
    if (filter === 'all') {
      params.delete('filter');
    } else {
      params.set('filter', filter);
    }
    router.push(`/tasks${params.toString() ? `?${params.toString()}` : ''}`);
  };

  const filters: {
    key: FilterType;
    label: string;
    shortLabel: string;
    icon: typeof Layers;
  }[] = [
    { key: 'all', label: 'All Tasks', shortLabel: 'All', icon: Layers },
    { key: 'active', label: 'Active', shortLabel: 'Active', icon: Circle },
    { key: 'completed', label: 'Completed', shortLabel: 'Done', icon: CheckCircle2 },
  ];

  return (
    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
      {/* Filter buttons */}
      <div
        className="flex items-center gap-1 p-1 rounded-xl bg-muted/50 w-fit"
        role="group"
        aria-label="Filter tasks"
      >
        {filters.map(({ key, label, shortLabel, icon: Icon }) => {
          const isActive = currentFilter === key;

          return (
            <Button
              key={key}
              variant="ghost"
              size="sm"
              onClick={() => handleFilterChange(key)}
              aria-pressed={isActive}
              className={`gap-2 h-10 sm:h-9 px-3 sm:px-4 rounded-lg transition-all duration-200 ${
                isActive
                  ? 'bg-background shadow-sm text-foreground hover:bg-background'
                  : 'hover:bg-background/50 text-muted-foreground hover:text-foreground'
              }`}
            >
              <Icon className={`w-4 h-4 ${isActive ? 'text-primary' : ''}`} />
              <span className="sm:hidden">{shortLabel}</span>
              <span className="hidden sm:inline">{label}</span>
              <span
                className={`min-w-[20px] h-5 px-1.5 text-xs font-medium rounded-full flex items-center justify-center transition-colors ${
                  isActive
                    ? 'bg-primary/10 text-primary'
                    : 'bg-muted text-muted-foreground'
                }`}
              >
                {counts[key]}
              </span>
            </Button>
          );
        })}
      </div>

      {/* Summary text */}
      <div className="flex items-center gap-2 text-sm text-muted-foreground">
        <ListTodo className="w-4 h-4" />
        <span>
          {counts.active === 0 ? (
            <span className="text-green-600 dark:text-green-400 font-medium">
              All tasks completed!
            </span>
          ) : (
            <>
              <span className="font-semibold text-foreground">{counts.active}</span>{' '}
              task{counts.active !== 1 ? 's' : ''} remaining
            </>
          )}
        </span>
      </div>
    </div>
  );
}
