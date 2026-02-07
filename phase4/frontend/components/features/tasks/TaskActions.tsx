// T058, T059, T060, T061, T062 - TaskActions component with delete confirmation dialog
// Extracts task action logic (edit, delete) from TaskCard into a separate component
// Uses shadcn/ui Dialog for accessible delete confirmation

'use client';

import { useState } from 'react';
import Link from 'next/link';
import { Task } from '@/lib/types/task';
import { apiClient } from '@/lib/api-client';
import { Button } from '@/components/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
  DialogClose,
} from '@/components/ui/dialog';
import { toast } from 'sonner';

interface TaskActionsProps {
  task: Task;
  onDelete: (taskId: number) => void;
  variant?: 'desktop' | 'mobile';
}

export default function TaskActions({ task, onDelete, variant = 'desktop' }: TaskActionsProps) {
  const [isDeleting, setIsDeleting] = useState(false);
  const [isDialogOpen, setIsDialogOpen] = useState(false);

  // T060 - Delete API call with optimistic UI and error handling
  const handleDelete = async () => {
    setIsDeleting(true);

    try {
      await apiClient.tasks.delete(task.id);
      // T062 - Only call onDelete after successful API response
      onDelete(task.id);
      toast.success('Task deleted');
      setIsDialogOpen(false);
    } catch {
      // T062 - Handle delete errors: show toast, keep task visible
      setIsDeleting(false);
      toast.error('Failed to delete task', {
        description: 'Please try again',
      });
    }
  };

  // T059 - Delete confirmation dialog using shadcn/ui Dialog
  const DeleteDialog = (
    <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
      <DialogTrigger asChild>
        {variant === 'desktop' ? (
          <Button
            variant="ghost"
            size="sm"
            aria-label={`Delete task: ${task.title}`}
            className="text-destructive hover:text-destructive"
          >
            Delete
          </Button>
        ) : (
          <button
            aria-label={`Delete task: ${task.title}`}
            className="flex-1 flex items-center justify-center py-3 text-sm font-medium text-destructive hover:bg-accent/50 transition-colors min-h-[44px]"
          >
            Delete
          </button>
        )}
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Delete Task</DialogTitle>
          <DialogDescription>
            Are you sure you want to delete &quot;{task.title}&quot;? This action cannot be undone.
          </DialogDescription>
        </DialogHeader>
        <DialogFooter className="gap-2 sm:gap-0">
          <DialogClose asChild>
            <Button
              variant="outline"
              disabled={isDeleting}
              className="min-h-[44px] sm:min-h-0"
            >
              Cancel
            </Button>
          </DialogClose>
          <Button
            variant="destructive"
            onClick={handleDelete}
            disabled={isDeleting}
            className="min-h-[44px] sm:min-h-0"
          >
            {isDeleting ? 'Deleting...' : 'Delete'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );

  // Desktop variant: inline buttons
  if (variant === 'desktop') {
    return (
      <div className="hidden sm:flex gap-2 flex-shrink-0">
        {/* T056 - Edit button linking to task detail page */}
        <Button variant="ghost" size="sm" asChild>
          <Link
            href={`/tasks/${task.id}`}
            aria-label={`Edit task: ${task.title}`}
          >
            Edit
          </Link>
        </Button>
        {/* T058, T059 - Delete with confirmation dialog */}
        {DeleteDialog}
      </div>
    );
  }

  // Mobile variant: full-width action row
  return (
    <div className="flex sm:hidden border-t">
      {/* T056 - Edit link for mobile */}
      <Link
        href={`/tasks/${task.id}`}
        aria-label={`Edit task: ${task.title}`}
        className="flex-1 flex items-center justify-center py-3 text-sm font-medium hover:bg-accent/50 transition-colors min-h-[44px]"
      >
        Edit
      </Link>
      <div className="w-px bg-border" />
      {/* T058, T059 - Delete with confirmation dialog */}
      {DeleteDialog}
    </div>
  );
}
