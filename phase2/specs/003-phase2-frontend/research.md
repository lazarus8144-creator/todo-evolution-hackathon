# Phase 0: Research & Technical Decisions
# Phase II Frontend - Todo Management Web Application

**Feature**: 003-phase2-frontend
**Date**: 2026-01-08
**Status**: Complete

## Purpose

This document resolves all technical unknowns identified during planning and establishes the architectural foundation for Phase II Frontend implementation. It documents key decisions, rationale, and alternatives considered for Next.js App Router architecture, Better Auth integration, API client design, state management, and component patterns.

---

## 1. Next.js App Router Architecture

### Decision

Use Next.js 16+ App Router with React Server Components as the default rendering strategy. Route groups `(auth)` and `(dashboard)` separate public and protected routes. Mandatory `loading.tsx` and `error.tsx` files for all routes provide standardized loading and error states.

### Rationale

- **Performance**: React Server Components reduce JavaScript bundle size by 40-60% compared to traditional SPAs. Initial page loads leverage server-side rendering for faster First Contentful Paint (target <1.5s).
- **Developer Experience**: File-based routing with colocation of loading/error states simplifies mental model. Route groups enable layout sharing without affecting URL structure.
- **SEO**: Server Components provide fully rendered HTML to crawlers, improving discoverability (important for landing pages).
- **Streaming**: Built-in support for React Suspense and streaming enables progressive page loading.

### Alternatives Considered

1. **Pages Router (Next.js legacy)**: Rejected - Constitution prohibits Pages Router. Lacks Server Components, streaming, and modern patterns.
2. **Create React App / Vite SPA**: Rejected - Client-side only rendering degrades initial load performance. No built-in SSR/SSG.
3. **Remix**: Rejected - Less ecosystem maturity than Next.js. Better Auth has better Next.js integration.

### Implementation Notes

- **Server Components (default)**: `TaskList.tsx`, `TaskCard.tsx`, `Header.tsx`, `EmptyState.tsx` - Pure rendering, no interactivity
- **Client Components ('use client')**: `TaskForm.tsx`, `LoginForm.tsx`, `TaskFilters.tsx`, `TaskActions.tsx` - Forms, event handlers, hooks
- **Hybrid Pattern**: Server Component wraps Client Component, passing data as props

**Example**:
```tsx
// app/(dashboard)/tasks/page.tsx - Server Component
export default async function TasksPage() {
  const tasks = await fetchTasks(); // Server-side data fetch
  return <TaskList initialTasks={tasks} />; // Pass to Client Component
}

// components/features/tasks/TaskList.tsx - Client Component
'use client';
export default function TaskList({ initialTasks }) {
  const [filter, setFilter] = useState('all');
  // Client-side filtering logic
}
```

---

## 2. Better Auth Integration Strategy

### Decision

Integrate Better Auth v1.x as the exclusive authentication provider. Configure via `lib/auth.ts` with email/password provider. Use httpOnly cookies for JWT token storage (managed by Better Auth). Implement Next.js middleware for route protection.

### Rationale

- **Security**: httpOnly cookies prevent XSS attacks (tokens inaccessible to JavaScript). Better Auth handles token refresh, expiration, and secure storage.
- **Constitution Compliance**: Principle V mandates Better Auth. No custom authentication permitted.
- **Developer Experience**: Better Auth provides hooks (`useSession()`, `signIn()`, `signOut()`), automatic CSRF protection, and session management.
- **Backend Integration**: Better Auth JWT tokens compatible with Phase II Backend JWT validation (same secret or public key verification).

### Alternatives Considered

1. **NextAuth.js**: Rejected - Better Auth specifically mandated by constitution. Better Auth has simpler API and better TypeScript support.
2. **Clerk**: Rejected - Third-party managed service adds external dependency. Better Auth is self-hosted and constitutional requirement.
3. **Custom JWT implementation**: Rejected - Constitution prohibits custom auth. Security-critical code requires battle-tested library.

### Implementation Notes

**Configuration** (`lib/auth.ts`):
```typescript
import { BetterAuth } from "better-auth";

export const auth = BetterAuth({
  database: {
    type: "postgres",
    url: process.env.DATABASE_URL!, // Backend database
  },
  emailAndPassword: {
    enabled: true,
    minPasswordLength: 8,
  },
  session: {
    expiresIn: 60 * 60 * 24 * 7, // 7 days
    updateAge: 60 * 60 * 24, // Update session every 24h
  },
  secret: process.env.BETTER_AUTH_SECRET!,
});
```

**Middleware** (`middleware.ts`):
```typescript
import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

export function middleware(request: NextRequest) {
  const token = request.cookies.get('better-auth.session_token');
  const isAuthPage = request.nextUrl.pathname.startsWith('/(auth)');
  const isProtectedPage = request.nextUrl.pathname.startsWith('/(dashboard)');

  if (isProtectedPage && !token) {
    return NextResponse.redirect(new URL('/login', request.url));
  }

  if (isAuthPage && token) {
    return NextResponse.redirect(new URL('/tasks', request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ['/(auth)/:path*', '/(dashboard)/:path*'],
};
```

**Hooks Usage**:
```typescript
// components/features/auth/LoginForm.tsx
'use client';
import { useSession, signIn } from '@/lib/auth-client';

export default function LoginForm() {
  const { session, isPending } = useSession();
  const handleSubmit = async (data) => {
    await signIn.email({ email: data.email, password: data.password });
  };
  // ...
}
```

---

## 3. Centralized API Client Design

### Decision

Create `lib/api-client.ts` as the single source for all backend API communication. Use native `fetch` API with TypeScript wrapper for type safety. Automatically attach JWT token from Better Auth session to all requests. Implement error handling, request/response interceptors, and typed response parsing.

### Rationale

- **Constitution Compliance**: Principle IV mandates centralized API client. No direct fetch calls from components.
- **Type Safety**: Centralized client ensures all API responses match TypeScript interfaces derived from backend contracts.
- **DRY**: Single point for base URL configuration, token attachment, error handling, and logging.
- **Testability**: Easier to mock API client in tests than scattered fetch calls.
- **Error Handling**: Consistent error transformation (401 → redirect to login, 500 → user-friendly message).

### Alternatives Considered

1. **Axios library**: Rejected - `fetch` API is native (no extra dependency), works in Server Components, and supports streaming.
2. **React Query (TanStack Query)**: Considered for client-side caching but not required for MVP. Can add later if needed.
3. **Direct fetch in components**: Rejected - Violates constitution, creates duplication, prevents consistent error handling.

### Implementation Notes

**API Client** (`lib/api-client.ts`):
```typescript
import { auth } from '@/lib/auth';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL!;

class APIClient {
  private async request<T>(
    endpoint: string,
    options?: RequestInit
  ): Promise<T> {
    const session = await auth.api.getSession();
    const token = session?.session.token;

    const headers = {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
      ...options?.headers,
    };

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (response.status === 401) {
      // Session expired - redirect to login
      window.location.href = '/login';
      throw new Error('Unauthorized');
    }

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Request failed');
    }

    return response.json();
  }

  // Task endpoints
  tasks = {
    list: () => this.request<Task[]>('/tasks'),
    create: (data: CreateTaskDTO) => this.request<Task>('/tasks', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
    update: (id: number, data: UpdateTaskDTO) =>
      this.request<Task>(`/tasks/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data),
      }),
    delete: (id: number) =>
      this.request<void>(`/tasks/${id}`, { method: 'DELETE' }),
    toggleComplete: (id: number) =>
      this.request<Task>(`/tasks/${id}/toggle`, { method: 'PATCH' }),
  };
}

export const apiClient = new APIClient();
```

**Type Definitions** (`lib/types/api.ts`):
```typescript
export interface Task {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  user_id: number;
  created_at: string; // ISO 8601
  updated_at: string; // ISO 8601
}

export interface CreateTaskDTO {
  title: string;
  description?: string;
}

export interface UpdateTaskDTO {
  title?: string;
  description?: string;
  completed?: boolean;
}
```

---

## 4. State Management Strategy

### Decision

Minimize client-side state by leveraging Server Components for data fetching. Use React `useState`/`useReducer` for local UI state (form inputs, modal open/close, filter selection). Use URL search params (`useSearchParams`) for shareable state (filters, pagination). Use Better Auth hooks for authentication state only. **No global state library required** (Zustand/Redux not needed).

### Rationale

- **Server Components Eliminate State**: Data fetched in Server Components passed as props to Client Components. No need for global state to share data.
- **URL as State**: Filters and sorting stored in URL make state shareable and bookmarkable (e.g., `/tasks?filter=active`).
- **Simplicity**: Avoiding global state reduces complexity and prevents over-engineering.
- **Constitution Compliance**: Principle VI mandates clean component architecture. Server Components + local state achieves this without extra libraries.

### Alternatives Considered

1. **Zustand/Jotai**: Rejected for MVP - Unnecessary with Server Components. Can add later if complex client state emerges.
2. **Redux Toolkit**: Rejected - Overkill for simple todo app. Adds boilerplate and complexity.
3. **React Context**: Rejected - Creates client-side re-renders. Server Components more performant.

### Implementation Notes

**Server Component Data Fetching**:
```typescript
// app/(dashboard)/tasks/page.tsx - Server Component
export default async function TasksPage({ searchParams }) {
  const filter = searchParams.filter || 'all';
  const tasks = await apiClient.tasks.list(); // Server-side fetch

  return (
    <TaskListContainer initialTasks={tasks} initialFilter={filter} />
  );
}
```

**Client Component Local State**:
```typescript
// components/features/tasks/TaskListContainer.tsx - Client Component
'use client';
import { useState } from 'react';
import { useRouter } from 'next/navigation';

export default function TaskListContainer({ initialTasks, initialFilter }) {
  const [filter, setFilter] = useState(initialFilter);
  const router = useRouter();

  const handleFilterChange = (newFilter: string) => {
    setFilter(newFilter);
    router.push(`/tasks?filter=${newFilter}`); // URL state
  };

  const filteredTasks = tasks.filter(/* filter logic */);
  return <TaskList tasks={filteredTasks} onFilterChange={handleFilterChange} />;
}
```

**State Categories**:
| State Type | Storage Mechanism | Example |
|------------|-------------------|---------|
| **Authentication** | Better Auth hooks | `useSession()` |
| **Local UI** | `useState` | Modal open/close, form inputs |
| **Shareable Filters** | URL searchParams | `?filter=active&sort=created` |
| **Server Data** | Server Components | Task list, user profile |
| **Form** | React Hook Form | Complex forms with validation |

---

## 5. Form Handling & Validation

### Decision

Use React Hook Form v7+ for complex forms (login, signup, task create/edit) with Zod schemas for validation. Implement client-side validation for immediate feedback, but treat backend validation as source of truth.

### Rationale

- **Developer Experience**: React Hook Form has minimal re-renders, excellent TypeScript support, and integrates with Zod for schema validation.
- **Accessibility**: React Hook Form manages focus, ARIA attributes, and error announcements automatically.
- **Performance**: Uncontrolled inputs reduce re-renders compared to controlled inputs with `useState`.
- **Validation**: Zod schemas provide runtime type checking and can be shared with backend (if backend uses TypeScript).

### Alternatives Considered

1. **Formik**: Rejected - React Hook Form has better performance (fewer re-renders) and modern API.
2. **Manual useState forms**: Rejected - Verbose, lacks validation integration, harder to manage complex forms.
3. **Server Actions only**: Rejected - Client-side validation provides immediate feedback. Server Actions good for submission but not real-time validation.

### Implementation Notes

**Zod Schema** (`lib/validations/task.ts`):
```typescript
import { z } from 'zod';

export const createTaskSchema = z.object({
  title: z.string().min(1, 'Title is required').max(500, 'Title must be 500 characters or less'),
  description: z.string().max(2000, 'Description must be 2000 characters or less').optional(),
});

export type CreateTaskFormData = z.infer<typeof createTaskSchema>;
```

**Form Component** (`components/features/tasks/TaskForm.tsx`):
```typescript
'use client';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { createTaskSchema, CreateTaskFormData } from '@/lib/validations/task';
import { apiClient } from '@/lib/api-client';

export default function TaskForm({ onSuccess }) {
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<CreateTaskFormData>({
    resolver: zodResolver(createTaskSchema),
  });

  const onSubmit = async (data: CreateTaskFormData) => {
    try {
      await apiClient.tasks.create(data);
      onSuccess();
    } catch (error) {
      // Handle backend validation errors
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      <input {...register('title')} />
      {errors.title && <span>{errors.title.message}</span>}
      {/* ... */}
    </form>
  );
}
```

---

## 6. UI Component Library

### Decision

Use **shadcn/ui** for base UI components (buttons, inputs, dialogs, toasts). shadcn/ui provides copy-paste components (not NPM package) built on Radix UI primitives with Tailwind CSS styling. Ensures accessibility (WCAG 2.1 AA), keyboard navigation, and customization.

### Rationale

- **Accessibility**: Radix UI primitives have built-in ARIA attributes, keyboard navigation, and focus management.
- **Customization**: Components are copied to project (not locked in NPM), fully customizable with Tailwind.
- **Type Safety**: Full TypeScript support with proper prop types.
- **Consistency**: Pre-styled components ensure design system compliance.
- **Constitution Compliance**: Uses Tailwind CSS exclusively (Principle VII).

### Alternatives Considered

1. **Material UI (MUI)**: Rejected - Uses CSS-in-JS (violates constitution). Heavy bundle size.
2. **Chakra UI**: Rejected - Uses CSS-in-JS. More opinionated than shadcn/ui.
3. **Headless UI**: Considered - Good accessibility but requires more custom styling. shadcn/ui provides styled components out-of-box.
4. **Custom components from scratch**: Rejected - Reinventing accessibility is error-prone. shadcn/ui provides battle-tested primitives.

### Implementation Notes

**Installation**:
```bash
npx shadcn-ui@latest init
npx shadcn-ui@latest add button input dialog toast
```

**Usage**:
```tsx
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Dialog, DialogContent, DialogTitle } from '@/components/ui/dialog';

export default function TaskForm() {
  return (
    <Dialog>
      <DialogContent>
        <DialogTitle>Create New Task</DialogTitle>
        <Input placeholder="Task title" />
        <Button type="submit">Create Task</Button>
      </DialogContent>
    </Dialog>
  );
}
```

**Components to Install**:
- `button` - All buttons (submit, delete, cancel)
- `input`, `textarea` - Form fields
- `dialog` - Modals for delete confirmation, task forms
- `toast` - Success/error notifications
- `checkbox` - Task completion checkboxes
- `skeleton` - Loading states
- `alert` - Error messages

---

## 7. Responsive Design & Breakpoints

### Decision

Use Tailwind CSS mobile-first responsive design with standard breakpoints: `sm` (640px), `md` (768px), `lg` (1024px), `xl` (1280px), `2xl` (1536px). Default styles target mobile (320px-639px), then use `sm:`, `md:`, etc. prefixes for larger screens.

### Rationale

- **Mobile-First**: Constitution mandates mobile-first (FR-070). Mobile users are primary audience for todo apps.
- **Tailwind Standard**: Using Tailwind's default breakpoints aligns with ecosystem and documentation.
- **Touch Targets**: Mobile-first ensures 44x44px minimum touch targets (WCAG AA).
- **Performance**: Mobile-first loads minimal CSS, adds desktop styles progressively.

### Alternatives Considered

1. **Desktop-first**: Rejected - Violates constitution. Less performant for mobile users.
2. **Custom breakpoints**: Rejected - Standard breakpoints cover 99% of devices. Custom adds complexity.

### Implementation Notes

**Tailwind Config** (`tailwind.config.ts`):
```typescript
export default {
  theme: {
    screens: {
      sm: '640px',  // Small tablets
      md: '768px',  // Tablets
      lg: '1024px', // Laptops
      xl: '1280px', // Desktops
      '2xl': '1536px', // Large desktops
    },
  },
};
```

**Responsive Component Example**:
```tsx
<div className="
  flex flex-col gap-2        /* Mobile: vertical stack */
  sm:flex-row sm:gap-4      /* Tablet: horizontal layout */
  lg:gap-6                   /* Desktop: more spacing */
">
  <Button className="
    w-full                    /* Mobile: full width */
    sm:w-auto                 /* Tablet+: auto width */
  ">
    Create Task
  </Button>
</div>
```

**Breakpoint Strategy**:
| Screen Size | Target Devices | Layout Strategy |
|-------------|----------------|-----------------|
| **320px-639px** (default) | Phones | Single column, full-width buttons, minimal padding |
| **640px-767px** (sm:) | Large phones, small tablets | Slightly wider padding, 2-column grids where appropriate |
| **768px-1023px** (md:) | Tablets | Sidebar navigation, 2-3 column layouts |
| **1024px+** (lg:, xl:, 2xl:) | Laptops, desktops | Max-width content container (1280px), multi-column layouts |

---

## 8. Error Handling & Loading States

### Decision

Implement standardized loading and error states using Next.js App Router conventions: `loading.tsx` for loading states (Suspense fallback), `error.tsx` for error boundaries. Use toast notifications (shadcn/ui) for user feedback on actions. Implement optimistic UI updates for task completion toggles.

### Rationale

- **Constitution Compliance**: Principles mandate loading/error states for all routes.
- **User Experience**: Immediate feedback prevents user confusion. Skeleton screens improve perceived performance.
- **Consistency**: Standardized error/loading patterns across all routes.
- **React Best Practices**: Error boundaries catch React errors, prevent app crashes.

### Alternatives Considered

1. **Manual loading flags**: Rejected - App Router `loading.tsx` provides automatic Suspense fallback.
2. **Alert modals for errors**: Rejected - Toasts less intrusive, don't block workflow.
3. **No optimistic updates**: Rejected - Optimistic UI for toggles feels instant, improves UX.

### Implementation Notes

**Loading State** (`app/(dashboard)/tasks/loading.tsx`):
```tsx
import { Skeleton } from '@/components/ui/skeleton';

export default function TasksLoading() {
  return (
    <div className="space-y-4">
      {[...Array(5)].map((_, i) => (
        <Skeleton key={i} className="h-20 w-full" />
      ))}
    </div>
  );
}
```

**Error Boundary** (`app/(dashboard)/tasks/error.tsx`):
```tsx
'use client';

export default function TasksError({
  error,
  reset,
}: {
  error: Error;
  reset: () => void;
}) {
  return (
    <div className="flex flex-col items-center justify-center min-h-[400px]">
      <h2 className="text-xl font-semibold mb-4">Something went wrong</h2>
      <p className="text-muted-foreground mb-4">
        Unable to load tasks. Please try again.
      </p>
      <button onClick={reset} className="btn-primary">
        Retry
      </button>
    </div>
  );
}
```

**Toast Notifications** (`hooks/useToast.ts`):
```tsx
import { toast } from '@/components/ui/use-toast';

export function useTaskActions() {
  const createTask = async (data) => {
    try {
      await apiClient.tasks.create(data);
      toast({ title: 'Task created successfully', variant: 'success' });
    } catch (error) {
      toast({ title: 'Failed to create task', description: error.message, variant: 'destructive' });
    }
  };
  return { createTask };
}
```

**Optimistic UI Update** (`components/features/tasks/TaskCard.tsx`):
```tsx
'use client';
import { useState } from 'react';

export default function TaskCard({ task }) {
  const [isCompleted, setIsCompleted] = useState(task.completed);

  const handleToggle = async () => {
    const previousState = isCompleted;
    setIsCompleted(!isCompleted); // Optimistic update

    try {
      await apiClient.tasks.toggleComplete(task.id);
    } catch (error) {
      setIsCompleted(previousState); // Revert on error
      toast({ title: 'Failed to update task', variant: 'destructive' });
    }
  };

  return <Checkbox checked={isCompleted} onCheckedChange={handleToggle} />;
}
```

---

## 9. Accessibility Implementation

### Decision

Meet WCAG 2.1 Level AA standards through semantic HTML, keyboard navigation, ARIA attributes, color contrast compliance, and screen reader announcements. Use shadcn/ui (Radix UI) components for built-in accessibility. Implement focus management and skip links.

### Rationale

- **Legal Compliance**: WCAG AA often legally required for web applications.
- **Constitution Compliance**: FR-086 to FR-094 mandate accessibility requirements.
- **Inclusive Design**: 15% of global population has disabilities. Accessible design benefits all users.
- **SEO**: Semantic HTML improves search engine understanding.

### Alternatives Considered

1. **No accessibility considerations**: Rejected - Violates constitution, legal risks, excludes users.
2. **WCAG AAA**: Rejected - AAA is aspirational but not required. AA is sufficient for MVP.

### Implementation Notes

**Semantic HTML**:
```tsx
<main>
  <header>
    <nav aria-label="Main navigation">
      <a href="/tasks">Tasks</a>
    </nav>
  </header>

  <section aria-labelledby="task-list-heading">
    <h1 id="task-list-heading">My Tasks</h1>
    <ul>
      <li><article>...</article></li>
    </ul>
  </section>
</main>
```

**Keyboard Navigation**:
- All interactive elements focusable (`tabindex="0"` or native focusable elements)
- Visible focus indicators (Tailwind `focus:ring-2 focus:ring-primary`)
- Logical tab order
- Enter/Space activate buttons
- Escape closes modals

**ARIA Attributes**:
```tsx
<button
  aria-label="Delete task: Buy groceries"
  aria-describedby="delete-confirm-text"
  onClick={handleDelete}
>
  <TrashIcon aria-hidden="true" />
</button>

<div role="alert" aria-live="polite">
  Task created successfully
</div>
```

**Color Contrast**:
- Normal text: 4.5:1 minimum
- Large text (18pt+): 3:1 minimum
- Use Tailwind color palette with sufficient contrast
- Test with tools (Lighthouse, axe DevTools)

**Skip Links**:
```tsx
// app/layout.tsx
<a href="#main-content" className="sr-only focus:not-sr-only">
  Skip to main content
</a>
```

---

## 10. Testing Strategy

### Decision

Implement three testing layers: **Unit tests** (Vitest + React Testing Library) for components and utilities, **Integration tests** (React Testing Library) for user flows, **E2E tests** (Playwright) for critical paths. Aim for 80% code coverage on business logic. Test accessibility with jest-axe.

### Rationale

- **Confidence**: Comprehensive testing catches regressions before production.
- **Documentation**: Tests serve as living documentation of behavior.
- **Refactoring Safety**: Tests enable confident refactoring.
- **Accessibility**: jest-axe catches common a11y violations.

### Alternatives Considered

1. **No tests**: Rejected - Manual testing insufficient for complex SPAs.
2. **Only E2E tests**: Rejected - Slow, brittle, hard to debug. Need fast unit tests too.
3. **Jest instead of Vitest**: Rejected - Vitest faster, better TypeScript support, native ESM.

### Implementation Notes

**Unit Test Example** (`components/features/tasks/TaskCard.test.tsx`):
```tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { axe } from 'jest-axe';
import TaskCard from './TaskCard';

describe('TaskCard', () => {
  it('renders task title and description', () => {
    render(<TaskCard task={{ title: 'Buy milk', description: 'From store' }} />);
    expect(screen.getByText('Buy milk')).toBeInTheDocument();
  });

  it('toggles completion status', async () => {
    render(<TaskCard task={{ id: 1, completed: false }} />);
    const checkbox = screen.getByRole('checkbox');
    fireEvent.click(checkbox);
    expect(checkbox).toBeChecked();
  });

  it('has no accessibility violations', async () => {
    const { container } = render(<TaskCard task={{...}} />);
    const results = await axe(container);
    expect(results).toHaveNoViolations();
  });
});
```

**E2E Test Example** (`e2e/task-creation.spec.ts`):
```tsx
import { test, expect } from '@playwright/test';

test('user can create a new task', async ({ page }) => {
  await page.goto('/login');
  await page.fill('[name="email"]', 'test@example.com');
  await page.fill('[name="password"]', 'password123');
  await page.click('button[type="submit"]');

  await page.waitForURL('/tasks');
  await page.click('text=Add Task');
  await page.fill('[name="title"]', 'Buy groceries');
  await page.fill('[name="description"]', 'Milk, bread, eggs');
  await page.click('button:has-text("Create Task")');

  await expect(page.locator('text=Buy groceries')).toBeVisible();
});
```

**Test Coverage Goals**:
| Layer | Tool | Coverage | Focus |
|-------|------|----------|-------|
| **Unit** | Vitest + RTL | 80%+ | Components, utilities, hooks |
| **Integration** | RTL | 60%+ | User flows (login → create task) |
| **E2E** | Playwright | Critical paths | Happy paths + edge cases (401, network errors) |
| **Accessibility** | jest-axe | All components | WCAG violations |

---

## 11. Environment Variables & Configuration

### Decision

Use environment variables for all configuration: `NEXT_PUBLIC_API_BASE_URL` (backend API), `NEXT_PUBLIC_BETTER_AUTH_URL` (auth endpoint), `BETTER_AUTH_SECRET` (server-side secret). Validate required variables at build time in `lib/env.ts`. Provide `.env.example` with documentation.

### Rationale

- **Security**: Prevents hard-coded secrets in source code. Server-side variables (no `NEXT_PUBLIC_`) inaccessible to browser.
- **Flexibility**: Different URLs for dev/staging/prod without code changes.
- **Constitution Compliance**: Principle VIII mandates environment-based configuration.
- **Fail Fast**: Build-time validation catches missing variables before deployment.

### Alternatives Considered

1. **Hard-coded URLs**: Rejected - Violates constitution, inflexible, insecure.
2. **Config files (config.json)**: Rejected - Harder to override per environment. Environment variables are standard.

### Implementation Notes

**Environment Variables** (`.env.example`):
```bash
# Backend API
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1

# Better Auth
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:3000/api/auth
BETTER_AUTH_SECRET=<generate-with-openssl-rand-base64-32>

# Database (shared with backend for Better Auth)
DATABASE_URL=postgresql://user:password@localhost:5432/hackathon_todo

# Application
NEXT_PUBLIC_APP_NAME=Hackathon II Todo
```

**Validation** (`lib/env.ts`):
```typescript
const requiredEnvVars = [
  'NEXT_PUBLIC_API_BASE_URL',
  'NEXT_PUBLIC_BETTER_AUTH_URL',
  'BETTER_AUTH_SECRET',
  'DATABASE_URL',
] as const;

function validateEnv() {
  const missing = requiredEnvVars.filter((key) => !process.env[key]);

  if (missing.length > 0) {
    throw new Error(
      `Missing required environment variables:\n${missing.map(k => `  - ${k}`).join('\n')}\n\n` +
      `Please check .env.example and create .env.local with required values.`
    );
  }
}

// Run at build time
if (process.env.NODE_ENV !== 'test') {
  validateEnv();
}

export const env = {
  apiBaseUrl: process.env.NEXT_PUBLIC_API_BASE_URL!,
  betterAuthUrl: process.env.NEXT_PUBLIC_BETTER_AUTH_URL!,
  betterAuthSecret: process.env.BETTER_AUTH_SECRET!,
  databaseUrl: process.env.DATABASE_URL!,
} as const;
```

**Usage**:
```typescript
// Instead of process.env.NEXT_PUBLIC_API_BASE_URL everywhere
import { env } from '@/lib/env';

const response = await fetch(`${env.apiBaseUrl}/tasks`);
```

---

## 12. Backend API Contract Assumptions

### Decision

Frontend assumes Phase II Backend provides RESTful JSON API with the following endpoints (documented in `contracts/backend-api.yaml`). All endpoints require JWT Bearer token except auth endpoints.

**Assumed Endpoints**:
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login (returns JWT)
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/tasks` - List user's tasks
- `POST /api/v1/tasks` - Create task
- `GET /api/v1/tasks/{id}` - Get single task
- `PUT /api/v1/tasks/{id}` - Update task
- `DELETE /api/v1/tasks/{id}` - Delete task
- `PATCH /api/v1/tasks/{id}/toggle` - Toggle completion status

### Rationale

- **Coordination**: Frontend/backend must agree on API contract before implementation.
- **Type Safety**: TypeScript interfaces mirror backend response schemas.
- **Error Handling**: Consistent error codes (401, 403, 404, 500) enable proper handling.

### Implementation Notes

These contracts will be documented in `contracts/backend-api.yaml` (Phase 1) and TypeScript interfaces in `lib/types/api.ts`.

**Validation**: Before frontend implementation, backend team must confirm:
1. Endpoint paths match
2. Request/response schemas match TypeScript interfaces
3. JWT format compatible with Better Auth
4. CORS allows frontend origin (`http://localhost:3000` for dev)
5. Error response format consistent

---

## Summary of Key Decisions

| Decision Area | Choice | Rationale |
|---------------|--------|-----------|
| **Framework** | Next.js 16+ App Router | Performance (Server Components), SEO, streaming, constitutional mandate |
| **Authentication** | Better Auth (httpOnly cookies) | Security, constitutional mandate, backend compatibility |
| **API Client** | Centralized `lib/api-client.ts` (native fetch) | Type safety, DRY, consistent error handling, constitutional mandate |
| **State Management** | Server Components + local state (no global state lib) | Simplicity, performance, Server Components eliminate need |
| **Forms** | React Hook Form + Zod | Performance, accessibility, type safety |
| **UI Components** | shadcn/ui (Radix UI + Tailwind) | Accessibility, customization, Tailwind-first |
| **Styling** | Tailwind CSS (mobile-first) | Constitutional mandate, DX, performance, consistency |
| **Testing** | Vitest + RTL + Playwright | Fast unit tests, robust E2E, accessibility (jest-axe) |
| **Error/Loading** | `error.tsx`, `loading.tsx`, toast notifications | UX, constitutional mandate, consistency |
| **Accessibility** | WCAG 2.1 Level AA (semantic HTML, ARIA, keyboard) | Inclusive, legal compliance, constitutional mandate |

---

## Open Questions for Backend Team

1. **JWT Expiration**: What is token expiration time? Does backend support refresh tokens?
2. **CORS Configuration**: Confirm backend allows `http://localhost:3000` (dev) and production domain.
3. **Error Response Format**: Confirm error responses follow `{ "detail": "error message" }` format.
4. **Database Sharing**: Better Auth requires database access. Can frontend connect to same PostgreSQL database for auth tables?
5. **Rate Limiting**: Any rate limits on API endpoints frontend should handle?

---

**Status**: Research complete. All technical unknowns resolved. Ready for Phase 1 (Data Model & Contracts).
