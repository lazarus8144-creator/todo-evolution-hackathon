# Phase 1: Data Model & Frontend Entities
# Phase II Frontend - Todo Management Web Application

**Feature**: 003-phase2-frontend
**Date**: 2026-01-08
**Status**: Complete

## Purpose

This document defines the frontend data model, TypeScript interfaces, validation schemas, and state management entities for Phase II Frontend. It establishes type contracts between frontend components and backend API, ensuring type safety and data consistency.

---

## 1. Core Entities

### 1.1 User Entity

**Description**: Represents an authenticated user in the system. Managed by Better Auth.

**TypeScript Interface** (`lib/types/user.ts`):
```typescript
export interface User {
  id: number;
  email: string;
  created_at: string; // ISO 8601 timestamp
  updated_at: string; // ISO 8601 timestamp
}

export interface UserSession {
  user: User;
  session: {
    token: string;       // JWT token (httpOnly cookie, not directly accessible)
    expiresAt: string;   // ISO 8601 timestamp
  };
}
```

**Validation Schema** (Zod):
```typescript
import { z } from 'zod';

export const userSchema = z.object({
  id: z.number().int().positive(),
  email: z.string().email(),
  created_at: z.string().datetime(),
  updated_at: z.string().datetime(),
});

export const loginSchema = z.object({
  email: z.string().email('Invalid email address'),
  password: z.string().min(8, 'Password must be at least 8 characters'),
});

export const signupSchema = z.object({
  email: z.string().email('Invalid email address'),
  password: z.string().min(8, 'Password must be at least 8 characters'),
  confirmPassword: z.string(),
}).refine((data) => data.password === data.confirmPassword, {
  message: 'Passwords do not match',
  path: ['confirmPassword'],
});

export type LoginFormData = z.infer<typeof loginSchema>;
export type SignupFormData = z.infer<typeof signupSchema>;
```

**State Management**:
- **Source of Truth**: Better Auth session (httpOnly cookie)
- **Access Pattern**: `useSession()` hook from Better Auth
- **Caching**: Better Auth handles session caching
- **Updates**: Login/logout via Better Auth methods

**Relationships**:
- User has many Tasks (one-to-many)
- User owns Session (one-to-one)

---

### 1.2 Task Entity

**Description**: Represents a todo item belonging to a specific user.

**TypeScript Interface** (`lib/types/task.ts`):
```typescript
export interface Task {
  id: number;
  title: string;              // 1-500 characters
  description: string | null; // 0-2000 characters, optional
  completed: boolean;
  user_id: number;            // Owner (foreign key)
  created_at: string;         // ISO 8601 timestamp
  updated_at: string;         // ISO 8601 timestamp
}

export interface TaskListItem {
  id: number;
  title: string;
  completed: boolean;
  created_at: string;
}

export interface TaskDetail extends Task {
  // Full task with all fields
}
```

**Validation Schema** (Zod):
```typescript
import { z } from 'zod';

export const taskSchema = z.object({
  id: z.number().int().positive(),
  title: z.string().min(1).max(500),
  description: z.string().max(2000).nullable(),
  completed: z.boolean(),
  user_id: z.number().int().positive(),
  created_at: z.string().datetime(),
  updated_at: z.string().datetime(),
});

export const createTaskSchema = z.object({
  title: z.string()
    .min(1, 'Title is required')
    .max(500, 'Title must be 500 characters or less')
    .trim(),
  description: z.string()
    .max(2000, 'Description must be 2000 characters or less')
    .trim()
    .optional()
    .or(z.literal('')),
});

export const updateTaskSchema = z.object({
  title: z.string()
    .min(1, 'Title is required')
    .max(500, 'Title must be 500 characters or less')
    .trim()
    .optional(),
  description: z.string()
    .max(2000, 'Description must be 2000 characters or less')
    .trim()
    .optional()
    .or(z.literal(''))
    .nullable(),
  completed: z.boolean().optional(),
});

export type CreateTaskFormData = z.infer<typeof createTaskSchema>;
export type UpdateTaskFormData = z.infer<typeof updateTaskSchema>;
```

**State Management**:
- **Source of Truth**: Backend API (PostgreSQL via FastAPI)
- **Access Pattern**:
  - **Server Components**: Direct fetch via API client (server-side)
  - **Client Components**: Props from Server Component or local state after mutation
- **Caching**: Server Components cache via Next.js fetch cache
- **Updates**: Optimistic UI for completion toggle; standard mutations for create/update/delete

**Relationships**:
- Task belongs to User (many-to-one)

**State Transitions**:
```
[Created] --> [Active] (completed: false)
          --> [Completed] (completed: true)
          --> [Deleted] (hard delete, no soft delete)

[Active] <--> [Completed] (toggle via PATCH /tasks/{id}/toggle)
```

---

### 1.3 API Response Types

**Description**: TypeScript types for backend API responses.

**Success Responses** (`lib/types/api.ts`):
```typescript
import { Task } from './task';
import { User } from './user';

// Auth responses
export interface LoginResponse {
  user: User;
  token: string; // JWT token
}

export interface RegisterResponse {
  user: User;
  token: string; // JWT token
}

// Task responses
export interface TaskListResponse {
  tasks: Task[];
  total: number;
}

export interface TaskResponse {
  task: Task;
}

export interface TaskDeleteResponse {
  success: boolean;
  message: string;
}
```

**Error Responses** (`lib/types/api.ts`):
```typescript
export interface APIError {
  detail: string;           // Error message
  code?: string;            // Error code (e.g., "VALIDATION_ERROR")
  field?: string;           // Field name for validation errors
  statusCode?: number;      // HTTP status code
}

export interface ValidationError extends APIError {
  code: 'VALIDATION_ERROR';
  field: string;
  detail: string;
}

export interface AuthenticationError extends APIError {
  code: 'AUTHENTICATION_ERROR';
  detail: string;
  statusCode: 401;
}

export interface AuthorizationError extends APIError {
  code: 'AUTHORIZATION_ERROR';
  detail: string;
  statusCode: 403;
}

export interface NotFoundError extends APIError {
  code: 'NOT_FOUND';
  detail: string;
  statusCode: 404;
}

export interface ServerError extends APIError {
  code: 'SERVER_ERROR';
  detail: string;
  statusCode: 500;
}
```

---

## 2. Data Transfer Objects (DTOs)

### 2.1 Authentication DTOs

**Login Request**:
```typescript
export interface LoginRequest {
  email: string;
  password: string;
}
```

**Register Request**:
```typescript
export interface RegisterRequest {
  email: string;
  password: string;
}
```

**Logout Request**:
```typescript
// No body - uses token from httpOnly cookie
export interface LogoutRequest {}
```

---

### 2.2 Task DTOs

**Create Task Request**:
```typescript
export interface CreateTaskRequest {
  title: string;              // Required, 1-500 chars
  description?: string;       // Optional, 0-2000 chars
}
```

**Update Task Request**:
```typescript
export interface UpdateTaskRequest {
  title?: string;             // Optional, 1-500 chars if provided
  description?: string | null; // Optional, 0-2000 chars if provided, null to clear
  completed?: boolean;        // Optional
}
```

**Toggle Completion Request**:
```typescript
// No body - backend toggles current state
export interface ToggleTaskRequest {}
```

**Delete Task Request**:
```typescript
// No body - task ID in URL path
export interface DeleteTaskRequest {}
```

---

## 3. UI State Models

### 3.1 Task Filter State

**Description**: Client-side filtering state for task list.

**TypeScript Interface** (`lib/types/ui.ts`):
```typescript
export type TaskFilter = 'all' | 'active' | 'completed';

export interface TaskFilterState {
  filter: TaskFilter;
  count: {
    all: number;
    active: number;
    completed: number;
  };
}
```

**Usage**:
```typescript
// URL state: /tasks?filter=active
// Component state
const [filter, setFilter] = useState<TaskFilter>('all');
```

---

### 3.2 Task Form State

**Description**: Form state for task creation/editing.

**TypeScript Interface** (`lib/types/ui.ts`):
```typescript
export interface TaskFormState {
  mode: 'create' | 'edit';
  isOpen: boolean;
  isSubmitting: boolean;
  error: string | null;
  initialData?: {
    title: string;
    description: string | null;
  };
}
```

**Usage**:
```typescript
const [formState, setFormState] = useState<TaskFormState>({
  mode: 'create',
  isOpen: false,
  isSubmitting: false,
  error: null,
});
```

---

### 3.3 Toast Notification State

**Description**: User feedback notifications.

**TypeScript Interface** (`lib/types/ui.ts`):
```typescript
export type ToastVariant = 'success' | 'error' | 'info' | 'warning';

export interface Toast {
  id: string;
  title: string;
  description?: string;
  variant: ToastVariant;
  duration?: number; // milliseconds, default 5000
}
```

**Usage**:
```typescript
import { toast } from '@/components/ui/use-toast';

toast({
  title: 'Task created successfully',
  variant: 'success',
  duration: 3000,
});
```

---

### 3.4 Loading State

**Description**: Async operation loading states.

**TypeScript Interface** (`lib/types/ui.ts`):
```typescript
export interface LoadingState {
  isLoading: boolean;
  error: string | null;
}

export interface AsyncState<T> {
  data: T | null;
  isLoading: boolean;
  error: string | null;
}
```

**Usage**:
```typescript
const [state, setState] = useState<AsyncState<Task[]>>({
  data: null,
  isLoading: true,
  error: null,
});
```

---

## 4. Validation Rules

### 4.1 Client-Side Validation

**Task Title**:
- Required: Yes
- Min length: 1 character
- Max length: 500 characters
- Trimmed: Yes (leading/trailing whitespace removed)
- Allowed characters: Any (UTF-8)

**Task Description**:
- Required: No
- Min length: 0 characters
- Max length: 2000 characters
- Trimmed: Yes
- Allowed characters: Any (UTF-8)
- Nullable: Yes (empty string converted to null)

**Email** (authentication):
- Required: Yes
- Format: Valid email (RFC 5322 compliant)
- Case-insensitive: Yes (converted to lowercase)

**Password** (authentication):
- Required: Yes
- Min length: 8 characters
- Max length: No limit (bcrypt truncates at 72 chars)
- Allowed characters: Any

---

### 4.2 Backend Validation (Source of Truth)

**Note**: Client-side validation provides immediate feedback, but backend validation is authoritative. Frontend must handle and display backend validation errors.

**Error Handling Pattern**:
```typescript
try {
  await apiClient.tasks.create(formData);
} catch (error) {
  if (error instanceof ValidationError) {
    // Field-level error
    setError(error.field, { message: error.detail });
  } else if (error instanceof APIError) {
    // General error
    toast({ title: 'Error', description: error.detail, variant: 'error' });
  }
}
```

---

## 5. Data Flow Diagrams

### 5.1 Task Creation Flow

```
User Action: Click "Add Task"
    ↓
Component: TaskForm (Client Component)
    ↓ (form opens)
User Input: Enter title & description
    ↓
Validation: Zod schema (createTaskSchema)
    ↓ (if valid)
Submission: onClick handler
    ↓
API Client: apiClient.tasks.create(data)
    ↓ (JWT auto-attached)
Backend API: POST /api/v1/tasks
    ↓ (backend validation + DB insert)
Response: 201 Created { task: Task }
    ↓
Component State: Close form, clear inputs
    ↓
UI Update: Show toast "Task created successfully"
    ↓
Navigation: Redirect to /tasks (Server Component fetches updated list)
    ↓
Display: New task appears in list
```

---

### 5.2 Task Completion Toggle Flow (Optimistic UI)

```
User Action: Click checkbox on TaskCard
    ↓
Component: TaskCard (Client Component)
    ↓
Optimistic Update: setCompleted(!completed) immediately
    ↓ (UI reflects new state instantly)
API Client: apiClient.tasks.toggleComplete(id)
    ↓ (JWT auto-attached)
Backend API: PATCH /api/v1/tasks/{id}/toggle
    ↓ (backend updates DB)
Success: 200 OK { task: Task }
    ↓
Confirm: State already matches backend response
    ↓
Display: Checkbox remains checked/unchecked

--- OR ---

Failure: Network error or 500 error
    ↓
Revert: setCompleted(previousState)
    ↓
Toast: "Failed to update task. Please try again."
```

---

### 5.3 Authentication Flow (Login)

```
User Action: Navigate to /login
    ↓
Component: LoginForm (Client Component)
    ↓
User Input: Enter email & password
    ↓
Validation: Zod schema (loginSchema)
    ↓ (if valid)
Submission: onClick handler
    ↓
Better Auth: signIn.email({ email, password })
    ↓
Backend API: POST /api/auth/login (Better Auth)
    ↓ (backend validates credentials)
Success: 200 OK + Set-Cookie (httpOnly JWT)
    ↓
Better Auth: Update session state
    ↓
Middleware: Detect authenticated session
    ↓
Redirect: Navigate to /tasks
    ↓
Server Component: Fetch user's tasks (JWT from cookie)
    ↓
Display: Task list page
```

---

## 6. Type Guards & Utilities

### 6.1 Type Guards

**TypeScript Type Guards** (`lib/types/guards.ts`):
```typescript
import { Task, User, APIError } from './index';

export function isTask(value: unknown): value is Task {
  return (
    typeof value === 'object' &&
    value !== null &&
    'id' in value &&
    'title' in value &&
    'completed' in value &&
    typeof (value as Task).id === 'number' &&
    typeof (value as Task).title === 'string' &&
    typeof (value as Task).completed === 'boolean'
  );
}

export function isUser(value: unknown): value is User {
  return (
    typeof value === 'object' &&
    value !== null &&
    'id' in value &&
    'email' in value &&
    typeof (value as User).id === 'number' &&
    typeof (value as User).email === 'string'
  );
}

export function isAPIError(error: unknown): error is APIError {
  return (
    typeof error === 'object' &&
    error !== null &&
    'detail' in error &&
    typeof (error as APIError).detail === 'string'
  );
}
```

---

### 6.2 Data Transformers

**Transform backend response to frontend model** (`lib/utils/transforms.ts`):
```typescript
import { Task } from '@/lib/types/task';

export function transformTaskResponse(raw: unknown): Task {
  // Validate and transform backend response
  if (!isTask(raw)) {
    throw new Error('Invalid task response from backend');
  }

  return {
    id: raw.id,
    title: raw.title.trim(),
    description: raw.description?.trim() || null,
    completed: raw.completed,
    user_id: raw.user_id,
    created_at: raw.created_at,
    updated_at: raw.updated_at,
  };
}

export function transformTaskListResponse(raw: unknown): Task[] {
  if (!Array.isArray(raw)) {
    throw new Error('Invalid task list response from backend');
  }

  return raw.map(transformTaskResponse);
}
```

---

## 7. Indexing & Lookup Strategies

### 7.1 Task Lookup

**By ID (single task)**:
```typescript
// Server Component
async function getTask(id: number): Promise<Task> {
  return await apiClient.tasks.getById(id);
}
```

**By Filter (client-side)**:
```typescript
// Client Component
function filterTasks(tasks: Task[], filter: TaskFilter): Task[] {
  switch (filter) {
    case 'active':
      return tasks.filter(t => !t.completed);
    case 'completed':
      return tasks.filter(t => t.completed);
    case 'all':
    default:
      return tasks;
  }
}
```

---

### 7.2 Task Sorting

**Default Sort**: Reverse chronological (newest first)

```typescript
function sortTasksByCreatedAt(tasks: Task[]): Task[] {
  return [...tasks].sort((a, b) =>
    new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  );
}
```

---

## 8. Data Caching Strategy

### 8.1 Server Component Caching

**Next.js Fetch Cache**:
```typescript
// Cached for 60 seconds (revalidate)
async function getTasks() {
  const res = await fetch(`${API_BASE_URL}/tasks`, {
    headers: { Authorization: `Bearer ${token}` },
    next: { revalidate: 60 }, // Cache for 60 seconds
  });
  return res.json();
}
```

**On-Demand Revalidation**:
```typescript
import { revalidatePath } from 'next/cache';

// After task creation/update/delete
revalidatePath('/tasks');
```

---

### 8.2 Client Component Caching

**No Client-Side Caching for MVP**:
- Server Components provide fresh data on navigation
- Optimistic UI for immediate feedback (completion toggle)
- Future: Consider React Query (TanStack Query) if caching needed

---

## 9. Entity Lifecycle & Ownership

### 9.1 Task Lifecycle

**States**:
1. **Created**: Task created with `completed: false`
2. **Active**: Task exists with `completed: false`
3. **Completed**: Task exists with `completed: true`
4. **Deleted**: Task hard-deleted from database (no soft delete)

**State Transitions**:
- Create → Active
- Active ↔ Completed (toggle)
- Any state → Deleted (irreversible)

**Ownership**:
- User creates tasks (user_id set to creator)
- User can only view/edit/delete their own tasks
- Backend enforces ownership (JWT user_id must match task.user_id)

---

### 9.2 User Lifecycle

**States**:
1. **Registered**: User account created
2. **Authenticated**: User logged in (session active)
3. **Unauthenticated**: User logged out (session expired/invalidated)

**State Transitions**:
- Register → Authenticated (auto-login after signup)
- Authenticated ↔ Unauthenticated (login/logout)

**Ownership**:
- User owns all their tasks
- Deleting user would require deleting all their tasks (out of scope for Phase II)

---

## 10. Type Safety Guarantees

### 10.1 Compile-Time Guarantees

✅ All API responses typed with TypeScript interfaces
✅ Zod schemas validate runtime data matches types
✅ Type guards ensure unknown data is validated before use
✅ No `any` types permitted (strict TypeScript mode)

### 10.2 Runtime Validation

✅ Form inputs validated with Zod before submission
✅ API responses validated with type guards
✅ Environment variables validated at build time
✅ Error responses conform to APIError interface

---

## Summary

**Frontend Data Model**:
- **2 Core Entities**: User, Task
- **8 DTOs**: Login, Register, CreateTask, UpdateTask, etc.
- **4 UI State Models**: TaskFilter, TaskFormState, Toast, LoadingState
- **Validation**: Zod schemas for all forms, backend validation as source of truth
- **Type Safety**: Strict TypeScript, no `any`, type guards, runtime validation
- **Caching**: Server Component fetch cache (60s revalidate), on-demand revalidation
- **Ownership**: Tasks belong to users, multi-tenant isolation enforced

**Ready for**: Phase 1 API Contracts (`contracts/backend-api.yaml`)
