// T052 - Task detail/edit page (Client Component fetching task)

'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import TaskForm from '@/components/features/tasks/TaskForm';
import { Task } from '@/lib/types/task';
import { getToken } from '@/lib/auth-client';

export default function TaskEditPage() {
  const params = useParams();
  const router = useRouter();
  const id = params.id as string;
  const taskId = parseInt(id, 10);

  const [task, setTask] = useState<Task | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isNaN(taskId)) {
      router.push('/tasks');
      return;
    }

    async function fetchTask() {
      try {
        const token = getToken();
        if (!token) {
          setError('Not authenticated');
          setLoading(false);
          return;
        }

        const response = await fetch(
          `${process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api/v1'}/tasks/${taskId}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        if (!response.ok) {
          if (response.status === 404) {
            router.push('/tasks');
            return;
          }
          setError('Failed to fetch task');
          setLoading(false);
          return;
        }

        const data = await response.json();
        setTask(data);
      } catch {
        setError('Failed to fetch task');
      } finally {
        setLoading(false);
      }
    }

    fetchTask();
  }, [taskId, router]);

  if (loading) {
    return (
      <section className="max-w-xl">
        <h1 className="text-3xl font-bold mb-6">Edit Task</h1>
        <div className="flex items-center justify-center py-12">
          <div className="animate-pulse text-muted-foreground">Loading task...</div>
        </div>
      </section>
    );
  }

  if (error || !task) {
    return (
      <section className="max-w-xl">
        <h1 className="text-3xl font-bold mb-6">Edit Task</h1>
        <div className="text-center py-12">
          <p className="text-destructive mb-4">{error || 'Task not found'}</p>
          <button
            onClick={() => router.push('/tasks')}
            className="text-primary hover:underline"
          >
            Back to tasks
          </button>
        </div>
      </section>
    );
  }

  return (
    <section className="max-w-xl">
      <h1 className="text-3xl font-bold mb-6">Edit Task</h1>
      <TaskForm mode="edit" task={task} />
    </section>
  );
}
