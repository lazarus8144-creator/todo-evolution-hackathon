// T040, T064, T065, T068, T072 - TaskList component (Client Component managing filter state, rendering TaskCard components)
// T072 - Responsive grid layout: single column on mobile, 2-column grid on large screens

'use client';

import { useState, useEffect } from 'react';
import { useSearchParams } from 'next/navigation';
import { Task } from '@/lib/types/task';
import TaskCard from './TaskCard';
import TaskFilters from './TaskFilters';
import EmptyState from './EmptyState';

interface TaskListProps {
  initialTasks: Task[];
  initialFilter: string;
}

export default function TaskList({ initialTasks, initialFilter }: TaskListProps) {
  // Defensive: ensure tasks is always an array
  const [tasks, setTasks] = useState(Array.isArray(initialTasks) ? initialTasks : []);
  const searchParams = useSearchParams();

  // T064 - Read filter from URL searchParams
  const filter = searchParams.get('filter') || initialFilter;

  // T065 - Client-side filtering logic
  const filteredTasks = tasks.filter((task) => {
    if (filter === 'active') return !task.completed;
    if (filter === 'completed') return task.completed;
    return true; // 'all'
  });

  // Calculate counts for filter badges
  const counts = {
    all: tasks.length,
    active: tasks.filter((t) => !t.completed).length,
    completed: tasks.filter((t) => t.completed).length,
  };

  // Sort by created_at descending (newest first)
  const sortedTasks = [...filteredTasks].sort(
    (a, b) =>
      new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  );

  // Handler for task updates (completion toggle)
  // T068 - Dynamic filter on toggle (update local state immediately)
  const handleTaskUpdate = (updatedTask: Task) => {
    setTasks((prev) =>
      prev.map((t) => (t.id === updatedTask.id ? updatedTask : t))
    );
  };

  // Handler for task deletion
  const handleTaskDelete = (taskId: number) => {
    setTasks((prev) => prev.filter((t) => t.id !== taskId));
  };

  // Sync with initialTasks when they change (e.g., after router.refresh)
  useEffect(() => {
    setTasks(Array.isArray(initialTasks) ? initialTasks : []);
  }, [initialTasks]);

  return (
    <div>
      {tasks.length > 0 && (
        <TaskFilters currentFilter={filter} counts={counts} />
      )}

      {sortedTasks.length === 0 ? (
        <EmptyState filter={filter} />
      ) : (
        <ul
          className="grid grid-cols-1 lg:grid-cols-2 gap-3 lg:gap-4"
          role="list"
          aria-label="Task list"
        >
          {sortedTasks.map((task) => (
            <TaskCard
              key={task.id}
              task={task}
              onUpdate={handleTaskUpdate}
              onDelete={handleTaskDelete}
            />
          ))}
        </ul>
      )}
    </div>
  );
}
