# Quickstart Guide: Phase II Frontend Integration

**Feature**: 003-phase2-frontend
**Date**: 2026-01-08
**Audience**: Developers implementing Phase II Frontend

## Purpose

This quickstart provides practical integration scenarios, code examples, and step-by-step workflows for implementing Phase II Frontend features. It demonstrates how to connect Next.js components to Better Auth and Backend API following constitutional principles.

---

## Prerequisites

Before starting implementation, ensure:

✅ **Phase II Backend** is running (`http://localhost:8000`)
✅ **PostgreSQL database** is accessible (for Better Auth tables)
✅ **Node.js 20+** installed
✅ **Environment variables** configured (see `.env.example`)
✅ **API contracts** reviewed (`contracts/backend-api.yaml`)

---

## Quick Setup

### 1. Project Initialization

```bash
# Create Next.js app with TypeScript and Tailwind
npx create-next-app@latest frontend --typescript --tailwind --app --no-src-dir

cd frontend

# Install dependencies
npm install better-auth react-hook-form @hookform/resolvers zod
npm install @radix-ui/react-dialog @radix-ui/react-toast
npm install -D @types/node

# Install shadcn/ui
npx shadcn-ui@latest init
npx shadcn-ui@latest add button input textarea dialog toast checkbox skeleton
```

### 2. Environment Configuration

Create `.env.local`:

```bash
# Backend API
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1

# Better Auth
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:3000/api/auth
BETTER_AUTH_SECRET=<generate-with: openssl rand -base64 32>

# Database (shared with backend for Better Auth)
DATABASE_URL=postgresql://user:password@localhost:5432/hackathon_todo
```

### 3. TypeScript Configuration

Update `tsconfig.json`:

```json
{
  "compilerOptions": {
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noImplicitReturns": true,
    "paths": {
      "@/*": ["./*"]
    }
  }
}
```

---

## Integration Scenario 1: User Authentication

### Step 1: Configure Better Auth

**File**: `lib/auth.ts`

```typescript
import { BetterAuth } from "better-auth";

export const auth = BetterAuth({
  database: {
    type: "postgres",
    url: process.env.DATABASE_URL!,
  },
  emailAndPassword: {
    enabled: true,
    minPasswordLength: 8,
  },
  session: {
    expiresIn: 60 * 60 * 24 * 7, // 7 days
    updateAge: 60 * 60 * 24, // Update every 24h
  },
  secret: process.env.BETTER_AUTH_SECRET!,
});
```

**File**: `lib/auth-client.ts`

```typescript
import { createAuthClient } from "better-auth/client";

export const authClient = createAuthClient({
  baseURL: process.env.NEXT_PUBLIC_BETTER_AUTH_URL!,
});

export const { signIn, signUp, signOut, useSession } = authClient;
```

### Step 2: Create Better Auth API Route

**File**: `app/api/auth/[...all]/route.ts`

```typescript
import { auth } from "@/lib/auth";
import { toNextJsHandler } from "better-auth/next-js";

export const { GET, POST } = toNextJsHandler(auth);
```

### Step 3: Build Login Form Component

**File**: `components/features/auth/LoginForm.tsx`

```typescript
'use client';

import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { signIn } from '@/lib/auth-client';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { toast } from '@/components/ui/use-toast';
import { useRouter } from 'next/navigation';

const loginSchema = z.object({
  email: z.string().email('Invalid email address'),
  password: z.string().min(8, 'Password must be at least 8 characters'),
});

type LoginFormData = z.infer<typeof loginSchema>;

export default function LoginForm() {
  const router = useRouter();
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
  });

  const onSubmit = async (data: LoginFormData) => {
    try {
      await signIn.email({
        email: data.email,
        password: data.password,
      });

      toast({
        title: 'Login successful',
        description: 'Redirecting to your tasks...',
        variant: 'success',
      });

      router.push('/tasks');
    } catch (error) {
      toast({
        title: 'Login failed',
        description: 'Invalid email or password',
        variant: 'destructive',
      });
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 w-full max-w-md">
      <div>
        <label htmlFor="email" className="block text-sm font-medium mb-1">
          Email
        </label>
        <Input
          id="email"
          type="email"
          autoComplete="email"
          {...register('email')}
          aria-invalid={errors.email ? 'true' : 'false'}
          aria-describedby={errors.email ? 'email-error' : undefined}
        />
        {errors.email && (
          <p id="email-error" className="text-sm text-red-600 mt-1" role="alert">
            {errors.email.message}
          </p>
        )}
      </div>

      <div>
        <label htmlFor="password" className="block text-sm font-medium mb-1">
          Password
        </label>
        <Input
          id="password"
          type="password"
          autoComplete="current-password"
          {...register('password')}
          aria-invalid={errors.password ? 'true' : 'false'}
          aria-describedby={errors.password ? 'password-error' : undefined}
        />
        {errors.password && (
          <p id="password-error" className="text-sm text-red-600 mt-1" role="alert">
            {errors.password.message}
          </p>
        )}
      </div>

      <Button
        type="submit"
        className="w-full"
        disabled={isSubmitting}
      >
        {isSubmitting ? 'Logging in...' : 'Log In'}
      </Button>
    </form>
  );
}
```

### Step 4: Create Login Page

**File**: `app/(auth)/login/page.tsx`

```typescript
import LoginForm from '@/components/features/auth/LoginForm';
import Link from 'next/link';

export default function LoginPage() {
  return (
    <main className="flex min-h-screen items-center justify-center p-4">
      <div className="w-full max-w-md space-y-6">
        <div className="text-center">
          <h1 className="text-3xl font-bold">Welcome Back</h1>
          <p className="text-muted-foreground mt-2">
            Log in to your account to manage your tasks
          </p>
        </div>

        <LoginForm />

        <p className="text-center text-sm text-muted-foreground">
          Don't have an account?{' '}
          <Link href="/signup" className="text-primary hover:underline">
            Sign up
          </Link>
        </p>
      </div>
    </main>
  );
}
```

### Step 5: Protect Routes with Middleware

**File**: `middleware.ts`

```typescript
import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

export function middleware(request: NextRequest) {
  const token = request.cookies.get('better-auth.session_token');
  const { pathname } = request.nextUrl;

  const isAuthPage = pathname.startsWith('/login') || pathname.startsWith('/signup');
  const isProtectedPage = pathname.startsWith('/tasks');

  // Redirect authenticated users away from auth pages
  if (isAuthPage && token) {
    return NextResponse.redirect(new URL('/tasks', request.url));
  }

  // Redirect unauthenticated users to login
  if (isProtectedPage && !token) {
    const loginUrl = new URL('/login', request.url);
    loginUrl.searchParams.set('redirect', pathname);
    return NextResponse.redirect(loginUrl);
  }

  return NextResponse.next();
}

export const config = {
  matcher: ['/login', '/signup', '/tasks/:path*'],
};
```

**Test**: Visit `http://localhost:3000/login`, enter credentials, verify redirect to `/tasks`

---

## Integration Scenario 2: Centralized API Client

### Step 1: Create API Client

**File**: `lib/api-client.ts`

```typescript
import { auth } from '@/lib/auth';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL!;

export class APIError extends Error {
  constructor(
    public detail: string,
    public statusCode?: number,
    public code?: string,
    public field?: string
  ) {
    super(detail);
    this.name = 'APIError';
  }
}

class APIClient {
  private async request<T>(
    endpoint: string,
    options?: RequestInit
  ): Promise<T> {
    // Get session token from Better Auth
    const session = await auth.api.getSession({
      headers: options?.headers as HeadersInit,
    });
    const token = session?.session.token;

    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
      ...options?.headers,
    };

    const url = `${API_BASE_URL}${endpoint}`;

    try {
      const response = await fetch(url, {
        ...options,
        headers,
      });

      // Handle 401: Redirect to login (session expired)
      if (response.status === 401) {
        if (typeof window !== 'undefined') {
          window.location.href = '/login?session=expired';
        }
        throw new APIError('Unauthorized', 401, 'AUTHENTICATION_ERROR');
      }

      // Handle other errors
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({
          detail: 'Request failed',
        }));

        throw new APIError(
          errorData.detail || 'Request failed',
          response.status,
          errorData.code,
          errorData.field
        );
      }

      // Handle 204 No Content (delete responses)
      if (response.status === 204) {
        return {} as T;
      }

      return response.json();
    } catch (error) {
      if (error instanceof APIError) {
        throw error;
      }

      // Network errors
      throw new APIError(
        'Network error. Please check your connection.',
        0,
        'NETWORK_ERROR'
      );
    }
  }

  // Task endpoints
  tasks = {
    list: () => this.request<Task[]>('/tasks'),

    getById: (id: number) => this.request<Task>(`/tasks/${id}`),

    create: (data: CreateTaskRequest) =>
      this.request<Task>('/tasks', {
        method: 'POST',
        body: JSON.stringify(data),
      }),

    update: (id: number, data: UpdateTaskRequest) =>
      this.request<Task>(`/tasks/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data),
      }),

    delete: (id: number) =>
      this.request<void>(`/tasks/${id}`, {
        method: 'DELETE',
      }),

    toggleComplete: (id: number) =>
      this.request<Task>(`/tasks/${id}/toggle`, {
        method: 'PATCH',
      }),
  };
}

export const apiClient = new APIClient();

// Type definitions
export interface Task {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  user_id: number;
  created_at: string;
  updated_at: string;
}

export interface CreateTaskRequest {
  title: string;
  description?: string;
}

export interface UpdateTaskRequest {
  title?: string;
  description?: string | null;
  completed?: boolean;
}
```

**Test**: Import `apiClient` in a Server Component, call `await apiClient.tasks.list()`

---

## Integration Scenario 3: Task List with Server Components

### Step 1: Create Task List Server Component

**File**: `app/(dashboard)/tasks/page.tsx`

```typescript
import { apiClient } from '@/lib/api-client';
import TaskList from '@/components/features/tasks/TaskList';
import { Button } from '@/components/ui/button';
import Link from 'next/link';

export default async function TasksPage({
  searchParams,
}: {
  searchParams: { filter?: string };
}) {
  const filter = searchParams.filter || 'all';

  // Server-side data fetching
  const tasks = await apiClient.tasks.list();

  return (
    <main className="container mx-auto p-4 max-w-4xl">
      <header className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">My Tasks</h1>
        <Link href="/tasks/new">
          <Button>Add Task</Button>
        </Link>
      </header>

      <TaskList initialTasks={tasks} initialFilter={filter} />
    </main>
  );
}
```

### Step 2: Create Task List Client Component

**File**: `components/features/tasks/TaskList.tsx`

```typescript
'use client';

import { useState } from 'react';
import { Task } from '@/lib/api-client';
import TaskCard from './TaskCard';
import TaskFilters from './TaskFilters';

interface TaskListProps {
  initialTasks: Task[];
  initialFilter: string;
}

export default function TaskList({ initialTasks, initialFilter }: TaskListProps) {
  const [tasks, setTasks] = useState(initialTasks);
  const [filter, setFilter] = useState(initialFilter);

  const filteredTasks = tasks.filter((task) => {
    if (filter === 'active') return !task.completed;
    if (filter === 'completed') return task.completed;
    return true; // 'all'
  });

  const handleTaskUpdate = (updatedTask: Task) => {
    setTasks((prev) =>
      prev.map((t) => (t.id === updatedTask.id ? updatedTask : t))
    );
  };

  const handleTaskDelete = (taskId: number) => {
    setTasks((prev) => prev.filter((t) => t.id !== taskId));
  };

  if (filteredTasks.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-muted-foreground text-lg">
          {filter === 'all'
            ? 'No tasks yet. Create your first task to get started!'
            : `No ${filter} tasks.`}
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <TaskFilters currentFilter={filter} onFilterChange={setFilter} />

      <ul className="space-y-2">
        {filteredTasks.map((task) => (
          <TaskCard
            key={task.id}
            task={task}
            onUpdate={handleTaskUpdate}
            onDelete={handleTaskDelete}
          />
        ))}
      </ul>
    </div>
  );
}
```

### Step 3: Create Task Card Component (Optimistic UI)

**File**: `components/features/tasks/TaskCard.tsx`

```typescript
'use client';

import { useState } from 'react';
import { Task, apiClient } from '@/lib/api-client';
import { Checkbox } from '@/components/ui/checkbox';
import { Button } from '@/components/ui/button';
import { toast } from '@/components/ui/use-toast';
import { Trash2, Edit } from 'lucide-react';

interface TaskCardProps {
  task: Task;
  onUpdate: (task: Task) => void;
  onDelete: (taskId: number) => void;
}

export default function TaskCard({ task, onUpdate, onDelete }: TaskCardProps) {
  const [isCompleted, setIsCompleted] = useState(task.completed);
  const [isDeleting, setIsDeleting] = useState(false);

  const handleToggle = async () => {
    const previousState = isCompleted;
    setIsCompleted(!isCompleted); // Optimistic update

    try {
      const updatedTask = await apiClient.tasks.toggleComplete(task.id);
      onUpdate(updatedTask);
    } catch (error) {
      // Revert on error
      setIsCompleted(previousState);
      toast({
        title: 'Failed to update task',
        description: 'Please try again',
        variant: 'destructive',
      });
    }
  };

  const handleDelete = async () => {
    if (!confirm('Are you sure you want to delete this task?')) {
      return;
    }

    setIsDeleting(true);

    try {
      await apiClient.tasks.delete(task.id);
      onDelete(task.id);
      toast({
        title: 'Task deleted',
        variant: 'success',
      });
    } catch (error) {
      setIsDeleting(false);
      toast({
        title: 'Failed to delete task',
        description: 'Please try again',
        variant: 'destructive',
      });
    }
  };

  return (
    <li className="flex items-start gap-3 p-4 border rounded-lg hover:bg-accent/50 transition-colors">
      <Checkbox
        checked={isCompleted}
        onCheckedChange={handleToggle}
        aria-label={`Mark "${task.title}" as ${isCompleted ? 'incomplete' : 'complete'}`}
      />

      <div className="flex-1 min-w-0">
        <h3 className={`font-medium ${isCompleted ? 'line-through text-muted-foreground' : ''}`}>
          {task.title}
        </h3>
        {task.description && (
          <p className="text-sm text-muted-foreground mt-1">{task.description}</p>
        )}
        <p className="text-xs text-muted-foreground mt-2">
          Created {new Date(task.created_at).toLocaleDateString()}
        </p>
      </div>

      <div className="flex gap-2">
        <Button
          variant="ghost"
          size="icon"
          aria-label={`Edit task: ${task.title}`}
          asChild
        >
          <a href={`/tasks/${task.id}`}>
            <Edit className="h-4 w-4" />
          </a>
        </Button>

        <Button
          variant="ghost"
          size="icon"
          aria-label={`Delete task: ${task.title}`}
          onClick={handleDelete}
          disabled={isDeleting}
        >
          <Trash2 className="h-4 w-4" />
        </Button>
      </div>
    </li>
  );
}
```

**Test**: Visit `/tasks`, verify tasks display, toggle completion, delete task

---

## Integration Scenario 4: Create Task Form

### Step 1: Create Task Form Component

**File**: `components/features/tasks/TaskForm.tsx`

```typescript
'use client';

import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { apiClient } from '@/lib/api-client';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { toast } from '@/components/ui/use-toast';
import { useRouter } from 'next/navigation';

const createTaskSchema = z.object({
  title: z.string().min(1, 'Title is required').max(500, 'Title must be 500 characters or less'),
  description: z.string().max(2000, 'Description must be 2000 characters or less').optional(),
});

type CreateTaskFormData = z.infer<typeof createTaskSchema>;

export default function TaskForm() {
  const router = useRouter();
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
    reset,
  } = useForm<CreateTaskFormData>({
    resolver: zodResolver(createTaskSchema),
  });

  const onSubmit = async (data: CreateTaskFormData) => {
    try {
      await apiClient.tasks.create(data);

      toast({
        title: 'Task created successfully',
        variant: 'success',
      });

      reset();
      router.push('/tasks');
      router.refresh(); // Refresh Server Component
    } catch (error) {
      toast({
        title: 'Failed to create task',
        description: error instanceof Error ? error.message : 'Please try again',
        variant: 'destructive',
      });
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <div>
        <label htmlFor="title" className="block text-sm font-medium mb-1">
          Title <span className="text-red-600">*</span>
        </label>
        <Input
          id="title"
          placeholder="e.g., Buy groceries"
          {...register('title')}
          aria-invalid={errors.title ? 'true' : 'false'}
          aria-describedby={errors.title ? 'title-error' : undefined}
        />
        {errors.title && (
          <p id="title-error" className="text-sm text-red-600 mt-1" role="alert">
            {errors.title.message}
          </p>
        )}
      </div>

      <div>
        <label htmlFor="description" className="block text-sm font-medium mb-1">
          Description (optional)
        </label>
        <Textarea
          id="description"
          placeholder="Add details about this task..."
          rows={4}
          {...register('description')}
          aria-invalid={errors.description ? 'true' : 'false'}
          aria-describedby={errors.description ? 'description-error' : undefined}
        />
        {errors.description && (
          <p id="description-error" className="text-sm text-red-600 mt-1" role="alert">
            {errors.description.message}
          </p>
        )}
      </div>

      <div className="flex gap-2">
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? 'Creating...' : 'Create Task'}
        </Button>
        <Button type="button" variant="outline" onClick={() => router.back()}>
          Cancel
        </Button>
      </div>
    </form>
  );
}
```

**Test**: Navigate to `/tasks/new`, create task, verify redirect and task appears in list

---

## Common Patterns

### Pattern 1: Error Handling

```typescript
try {
  const result = await apiClient.tasks.create(data);
  // Success
} catch (error) {
  if (error instanceof APIError) {
    if (error.statusCode === 401) {
      // Redirect to login (already handled by API client)
    } else if (error.statusCode === 400 && error.field) {
      // Field-level validation error
      setError(error.field, { message: error.detail });
    } else {
      // General error
      toast({ title: 'Error', description: error.detail, variant: 'destructive' });
    }
  } else {
    // Network or unknown error
    toast({ title: 'Error', description: 'An unexpected error occurred', variant: 'destructive' });
  }
}
```

### Pattern 2: Loading States

```typescript
// Server Component loading state
// File: app/(dashboard)/tasks/loading.tsx
export default function TasksLoading() {
  return <Skeleton className="h-96 w-full" />;
}

// Client Component loading state
const [isLoading, setIsLoading] = useState(false);

const handleAction = async () => {
  setIsLoading(true);
  try {
    await apiClient.tasks.delete(id);
  } finally {
    setIsLoading(false);
  }
};
```

### Pattern 3: Optimistic Updates

```typescript
const [localState, setLocalState] = useState(initialState);

const handleUpdate = async () => {
  const previousState = localState;
  setLocalState(newState); // Immediate UI update

  try {
    const result = await apiClient.tasks.update(id, newState);
    setLocalState(result); // Confirm with server response
  } catch (error) {
    setLocalState(previousState); // Revert on error
    toast({ title: 'Update failed', variant: 'destructive' });
  }
};
```

---

## Next Steps

1. **Implement Signup** (similar to Login)
2. **Add Task Editing** (reuse TaskForm with mode='edit')
3. **Add Filters** (All/Active/Completed toggle)
4. **Add Tests** (Unit: RTL, E2E: Playwright)
5. **Deploy** (Vercel for frontend, verify CORS)

---

## Troubleshooting

**Issue**: 401 Unauthorized on API calls
- **Fix**: Verify JWT token in cookies, check `DATABASE_URL` for Better Auth, ensure backend accepts token

**Issue**: CORS errors
- **Fix**: Backend must allow frontend origin (`http://localhost:3000` in dev)

**Issue**: "Missing environment variable"
- **Fix**: Check `.env.local` exists, restart dev server after adding variables

**Issue**: Hydration errors
- **Fix**: Ensure no conditional rendering based on client-only state (useEffect for client-only logic)

---

**Status**: Quickstart complete. Ready for implementation with `/sp.tasks`.
