// T043, T055, T074, T075 - TaskForm component with mobile-first responsive design
//
// SPEC DEVIATION (T074): The spec suggested "full-screen overlay on mobile, modal on desktop".
// INTENTIONAL CHOICE: TaskForm is rendered on dedicated pages (/tasks/new, /tasks/[id]) instead.
// RATIONALE:
// - Dedicated pages provide better UX for form completion (no accidental dismiss)
// - URL-based navigation supports browser back/forward and deep linking
// - Simpler state management without modal open/close complexity
// - Mobile users get a full-page experience naturally via App Router navigation
// - Consistent with Next.js App Router architecture patterns

'use client';

import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useRouter } from 'next/navigation';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { createTaskSchema, CreateTaskFormData } from '@/lib/validations/task';
import { apiClient } from '@/lib/api-client';
import { Task } from '@/lib/types/task';

interface TaskFormProps {
  mode: 'create' | 'edit';
  task?: Task;
}

export default function TaskForm({ mode, task }: TaskFormProps) {
  const router = useRouter();
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<CreateTaskFormData>({
    resolver: zodResolver(createTaskSchema),
    defaultValues: {
      title: task?.title || '',
      description: task?.description || '',
    },
  });

  // T047, T055 - Form submission logic (create or update)
  const onSubmit = async (data: CreateTaskFormData) => {
    try {
      if (mode === 'edit' && task) {
        await apiClient.tasks.update(task.id, {
          title: data.title,
          description: data.description || null,
        });
        toast.success('Task updated successfully');
      } else {
        await apiClient.tasks.create(data);
        toast.success('Task created successfully');
      }

      router.push('/tasks');
      router.refresh();
    } catch (error) {
      toast.error(`Failed to ${mode} task`, {
        description: error instanceof Error ? error.message : 'Please try again',
      });
    }
  };

  // T057 - Cancel functionality
  const handleCancel = () => {
    router.back();
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 sm:space-y-6">
      <div>
        <label
          htmlFor="title"
          className="block text-sm sm:text-base font-medium mb-1.5 sm:mb-2"
        >
          Title <span className="text-destructive">*</span>
        </label>
        {/* T074 - Full-width inputs on mobile, readable input sizes */}
        <Input
          id="title"
          placeholder="e.g., Buy groceries"
          className="h-11 sm:h-10 text-base sm:text-sm"
          {...register('title')}
          aria-invalid={errors.title ? 'true' : 'false'}
          aria-describedby={errors.title ? 'title-error' : 'title-hint'}
        />
        {errors.title ? (
          <p
            id="title-error"
            className="text-sm text-destructive mt-1.5"
            role="alert"
          >
            {errors.title.message}
          </p>
        ) : (
          <p id="title-hint" className="text-xs text-muted-foreground mt-1.5">
            Maximum 500 characters
          </p>
        )}
      </div>

      <div>
        <label
          htmlFor="description"
          className="block text-sm sm:text-base font-medium mb-1.5 sm:mb-2"
        >
          Description (optional)
        </label>
        <Textarea
          id="description"
          placeholder="Add details about this task..."
          // T074 - Comfortable text area for touch input
          rows={5}
          className="text-base sm:text-sm min-h-[120px] sm:min-h-[100px]"
          {...register('description')}
          aria-invalid={errors.description ? 'true' : 'false'}
          aria-describedby={
            errors.description ? 'description-error' : 'description-hint'
          }
        />
        {errors.description ? (
          <p
            id="description-error"
            className="text-sm text-destructive mt-1.5"
            role="alert"
          >
            {errors.description.message}
          </p>
        ) : (
          <p id="description-hint" className="text-xs text-muted-foreground mt-1.5">
            Maximum 2000 characters
          </p>
        )}
      </div>

      {/* T075 - Full-width buttons on mobile, touch-friendly sizing */}
      <div className="flex flex-col sm:flex-row gap-3 pt-2">
        <Button
          type="submit"
          disabled={isSubmitting}
          className="w-full sm:w-auto min-h-[44px] sm:min-h-0"
        >
          {isSubmitting
            ? mode === 'edit'
              ? 'Saving...'
              : 'Creating...'
            : mode === 'edit'
              ? 'Save Changes'
              : 'Create Task'}
        </Button>
        <Button
          type="button"
          variant="outline"
          onClick={handleCancel}
          className="w-full sm:w-auto min-h-[44px] sm:min-h-0"
        >
          Cancel
        </Button>
      </div>
    </form>
  );
}
