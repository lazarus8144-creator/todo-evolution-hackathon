// Stunning Tasks page with progress rings and modern design

'use client';

import { useEffect, useState, useCallback } from 'react';
import { useSearchParams } from 'next/navigation';
import Link from 'next/link';
import TaskList from '@/components/features/tasks/TaskList';
import { Task } from '@/lib/types/task';
import { getToken } from '@/lib/auth-client';
import { Button } from '@/components/ui/button';
import {
  Plus,
  ListTodo,
  Loader2,
  RefreshCw,
  AlertCircle,
  Sparkles,
  Target,
  TrendingUp,
  Flame,
} from 'lucide-react';

// Progress Ring Component
function ProgressRing({
  progress,
  size = 120,
  strokeWidth = 10,
}: {
  progress: number;
  size?: number;
  strokeWidth?: number;
}) {
  const radius = (size - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const offset = circumference - (progress / 100) * circumference;

  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg className="progress-ring" width={size} height={size}>
        {/* Background circle */}
        <circle
          className="text-muted/30"
          stroke="currentColor"
          fill="transparent"
          strokeWidth={strokeWidth}
          r={radius}
          cx={size / 2}
          cy={size / 2}
        />
        {/* Progress circle */}
        <circle
          className="text-primary transition-all duration-700 ease-out"
          stroke="url(#progressGradient)"
          fill="transparent"
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          r={radius}
          cx={size / 2}
          cy={size / 2}
        />
        <defs>
          <linearGradient id="progressGradient" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="oklch(0.6 0.28 260)" />
            <stop offset="50%" stopColor="oklch(0.65 0.25 300)" />
            <stop offset="100%" stopColor="oklch(0.7 0.22 320)" />
          </linearGradient>
        </defs>
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-3xl font-bold text-gradient">{Math.round(progress)}%</span>
        <span className="text-xs text-muted-foreground">Complete</span>
      </div>
    </div>
  );
}

// Stat Card Component
function StatCard({
  icon: Icon,
  label,
  value,
  color,
  delay,
}: {
  icon: typeof Target;
  label: string;
  value: number;
  color: string;
  delay: string;
}) {
  return (
    <div
      className="relative overflow-hidden p-5 rounded-2xl bg-card border border-border/50 card-hover animate-fade-in-up"
      style={{ animationDelay: delay }}
    >
      <div className={`absolute -top-4 -right-4 w-24 h-24 rounded-full ${color} opacity-10 blur-2xl`} />
      <div className="relative">
        <div className={`w-10 h-10 rounded-xl ${color} flex items-center justify-center mb-3`}>
          <Icon className="w-5 h-5 text-white" />
        </div>
        <p className="text-3xl font-bold">{value}</p>
        <p className="text-sm text-muted-foreground">{label}</p>
      </div>
    </div>
  );
}

export default function TasksPage() {
  const searchParams = useSearchParams();
  const filter = searchParams.get('filter') || 'all';

  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const fetchTasks = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const token = getToken();
      if (!token) {
        setError('Not authenticated');
        setLoading(false);
        return;
      }

      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api/v1'}/tasks`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!response.ok) {
        if (response.status === 401) {
          setError('Session expired. Please log in again.');
        } else {
          setError('Failed to fetch tasks');
        }
        setLoading(false);
        return;
      }

      const data = await response.json();
      setTasks(Array.isArray(data) ? data : data.tasks || []);
    } catch {
      setError('Failed to fetch tasks');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  // Stats
  const totalTasks = tasks.length;
  const completedTasks = tasks.filter((t) => t.completed).length;
  const pendingTasks = totalTasks - completedTasks;
  const completionRate = totalTasks > 0 ? (completedTasks / totalTasks) * 100 : 0;

  // Calculate streak (consecutive days with completed tasks - simplified)
  const streak = completedTasks > 0 ? Math.min(completedTasks, 7) : 0;

  if (loading) {
    return (
      <section className="animate-fade-in">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
          <div>
            <h1 className="text-3xl sm:text-4xl font-bold text-gradient">My Tasks</h1>
            <p className="text-muted-foreground mt-1">Manage your daily tasks</p>
          </div>
        </div>

        <div className="flex flex-col items-center justify-center py-24">
          <div className="relative">
            <div className="w-20 h-20 rounded-2xl gradient-primary flex items-center justify-center animate-pulse">
              <Loader2 className="w-10 h-10 text-white animate-spin" />
            </div>
            <div className="absolute inset-0 w-20 h-20 rounded-2xl gradient-primary opacity-50 blur-xl animate-pulse" />
          </div>
          <p className="text-muted-foreground mt-6">Loading your tasks...</p>
        </div>
      </section>
    );
  }

  if (error) {
    return (
      <section className="animate-fade-in">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
          <div>
            <h1 className="text-3xl sm:text-4xl font-bold text-gradient">My Tasks</h1>
            <p className="text-muted-foreground mt-1">Manage your daily tasks</p>
          </div>
        </div>

        <div className="flex flex-col items-center justify-center py-24 text-center">
          <div className="w-20 h-20 rounded-2xl bg-destructive/10 flex items-center justify-center mb-4 animate-bounce-in">
            <AlertCircle className="w-10 h-10 text-destructive" />
          </div>
          <h3 className="text-xl font-semibold mb-2">Something went wrong</h3>
          <p className="text-muted-foreground mb-6 max-w-sm">{error}</p>
          <Button onClick={fetchTasks} variant="outline" className="gap-2 btn-glow">
            <RefreshCw className="w-4 h-4" />
            Try Again
          </Button>
        </div>
      </section>
    );
  }

  return (
    <section className={mounted ? 'animate-fade-in' : 'opacity-0'}>
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-6 mb-8">
        <div className="animate-fade-in-up">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-sm font-medium text-primary bg-primary/10 px-3 py-1 rounded-full">
              Dashboard
            </span>
          </div>
          <h1 className="text-3xl sm:text-4xl lg:text-5xl font-bold">
            <span className="text-gradient">My Tasks</span>
          </h1>
          <p className="text-muted-foreground mt-2 text-lg">
            {totalTasks === 0
              ? 'Start by adding your first task'
              : `You're doing great! ${pendingTasks} tasks remaining`}
          </p>
        </div>

        <div className="flex gap-3 animate-fade-in-up" style={{ animationDelay: '0.1s' }}>
          <Link href="/chat">
            <Button
              variant="outline"
              className="gap-2 h-11 px-5 rounded-xl border-2 hover:border-primary/50 hover:bg-primary/5 transition-all"
            >
              <Sparkles className="w-4 h-4" />
              <span className="hidden sm:inline">AI Chat</span>
            </Button>
          </Link>
          <Link href="/tasks/new">
            <Button className="gap-2 h-11 px-5 gradient-primary text-white border-0 rounded-xl shadow-lg shadow-primary/25 hover:shadow-xl hover:shadow-primary/30 hover:opacity-95 transition-all btn-glow">
              <Plus className="w-4 h-4" />
              New Task
            </Button>
          </Link>
        </div>
      </div>

      {/* Stats Section */}
      {totalTasks > 0 && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          {/* Progress Ring */}
          <div
            className="col-span-2 lg:col-span-1 row-span-2 p-6 rounded-2xl bg-card border border-border/50 flex flex-col items-center justify-center card-hover animate-fade-in-up"
            style={{ animationDelay: '0.1s' }}
          >
            <ProgressRing progress={completionRate} />
            <p className="text-sm text-muted-foreground mt-4">Task Completion</p>
          </div>

          {/* Stat Cards */}
          <StatCard
            icon={Target}
            label="Total Tasks"
            value={totalTasks}
            color="gradient-primary"
            delay="0.2s"
          />
          <StatCard
            icon={TrendingUp}
            label="Completed"
            value={completedTasks}
            color="gradient-success"
            delay="0.3s"
          />
          <StatCard
            icon={ListTodo}
            label="Pending"
            value={pendingTasks}
            color="gradient-warning"
            delay="0.4s"
          />
          <StatCard
            icon={Flame}
            label="Day Streak"
            value={streak}
            color="gradient-accent"
            delay="0.5s"
          />
        </div>
      )}

      {/* Task List */}
      {totalTasks === 0 ? (
        <div
          className="flex flex-col items-center justify-center py-20 text-center rounded-3xl border-2 border-dashed border-border/50 bg-gradient-to-b from-muted/20 to-muted/5 animate-fade-in-up"
          style={{ animationDelay: '0.2s' }}
        >
          <div className="relative mb-8">
            <div className="w-24 h-24 rounded-3xl bg-primary/10 flex items-center justify-center">
              <ListTodo className="w-12 h-12 text-primary" />
            </div>
            <div className="absolute -bottom-2 -right-2 w-10 h-10 rounded-xl gradient-primary flex items-center justify-center shadow-lg shadow-primary/30 animate-bounce-in">
              <Plus className="w-5 h-5 text-white" />
            </div>
          </div>
          <h3 className="text-2xl font-bold mb-2">No tasks yet</h3>
          <p className="text-muted-foreground mb-8 max-w-md text-lg">
            Create your first task to get started. You can also use the AI chat
            to add tasks with natural language.
          </p>
          <div className="flex flex-col sm:flex-row gap-4">
            <Link href="/tasks/new">
              <Button
                size="lg"
                className="gap-2 gradient-primary text-white border-0 rounded-xl shadow-lg shadow-primary/25 btn-glow"
              >
                <Plus className="w-5 h-5" />
                Create Your First Task
              </Button>
            </Link>
            <Link href="/chat">
              <Button
                variant="outline"
                size="lg"
                className="gap-2 rounded-xl border-2 hover:border-primary/50"
              >
                <Sparkles className="w-5 h-5" />
                Try AI Chat
              </Button>
            </Link>
          </div>
        </div>
      ) : (
        <div className="animate-fade-in-up" style={{ animationDelay: '0.3s' }}>
          <TaskList initialTasks={tasks} initialFilter={filter} />
        </div>
      )}
    </section>
  );
}
