// Polished EmptyState with engaging design

import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { CheckCircle2, Circle, ListTodo, Sparkles, PartyPopper, Plus } from 'lucide-react';

interface EmptyStateProps {
  filter?: string;
}

export default function EmptyState({ filter = 'all' }: EmptyStateProps) {
  // Different states for different filters
  if (filter === 'active') {
    return (
      <div className="flex flex-col items-center justify-center py-16 text-center animate-fade-in-up">
        <div className="relative mb-6">
          <div className="w-20 h-20 rounded-2xl bg-green-500/10 flex items-center justify-center">
            <PartyPopper className="w-10 h-10 text-green-500" />
          </div>
          <div className="absolute -bottom-1 -right-1 w-8 h-8 rounded-lg bg-green-500 flex items-center justify-center shadow-lg shadow-green-500/30 animate-bounce-in">
            <CheckCircle2 className="w-4 h-4 text-white" />
          </div>
        </div>
        <h3 className="text-xl font-bold mb-2 text-green-600 dark:text-green-400">
          All caught up!
        </h3>
        <p className="text-muted-foreground max-w-sm">
          No active tasks remaining. You&apos;ve completed everything on your list.
          Take a break or add more tasks!
        </p>
        <Link href="/tasks/new" className="mt-6">
          <Button
            variant="outline"
            className="gap-2 rounded-xl border-2 hover:border-green-500/50 hover:bg-green-500/5"
          >
            <Plus className="w-4 h-4" />
            Add New Task
          </Button>
        </Link>
      </div>
    );
  }

  if (filter === 'completed') {
    return (
      <div className="flex flex-col items-center justify-center py-16 text-center animate-fade-in-up">
        <div className="relative mb-6">
          <div className="w-20 h-20 rounded-2xl bg-muted/50 flex items-center justify-center">
            <Circle className="w-10 h-10 text-muted-foreground/50" />
          </div>
        </div>
        <h3 className="text-xl font-bold mb-2">No completed tasks</h3>
        <p className="text-muted-foreground max-w-sm">
          You haven&apos;t completed any tasks yet. Get started by checking off
          your first task!
        </p>
        <Link href="/tasks?filter=active" className="mt-6">
          <Button variant="outline" className="gap-2 rounded-xl border-2">
            View Active Tasks
          </Button>
        </Link>
      </div>
    );
  }

  // Default empty state (all tasks)
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center rounded-3xl border-2 border-dashed border-border/50 bg-gradient-to-b from-muted/20 to-muted/5 animate-fade-in-up">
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
  );
}
