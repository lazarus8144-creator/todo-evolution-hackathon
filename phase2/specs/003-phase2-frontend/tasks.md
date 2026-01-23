# Tasks: Phase II Frontend - Todo Management Web Application

**Input**: Design documents from `/specs/003-phase2-frontend/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/backend-api.yaml

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

**Tests**: No explicit tests requested in specification - focus on implementation. Testing strategy defined but test tasks omitted per spec.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1-US8)
- Include exact file paths in descriptions

## Path Conventions

- **Frontend**: `frontend/` directory at repository root
- All paths relative to `frontend/` directory
- Next.js App Router structure: `app/`, `components/`, `lib/`, `hooks/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize Next.js project with TypeScript, Tailwind CSS, and essential dependencies

**Acceptance**: Project structure created, dependencies installed, basic configuration complete

- [X] T001 Create Next.js 16+ project with TypeScript and App Router in `frontend/` directory using `create-next-app`
- [X] T002 Install core dependencies: `better-auth`, `react-hook-form`, `@hookform/resolvers`, `zod` in frontend/package.json
- [X] T003 [P] Install shadcn/ui and configure in frontend/ (run `npx shadcn-ui@latest init`)
- [X] T004 [P] Install UI components via shadcn/ui: button, input, textarea, dialog, toast, checkbox, skeleton in frontend/components/ui/
- [X] T005 Configure TypeScript strict mode in frontend/tsconfig.json (strict: true, noUnusedLocals: true, noUnusedParameters: true)
- [X] T006 [P] Configure Tailwind CSS in frontend/tailwind.config.ts with mobile-first breakpoints (sm: 640px, md: 768px, lg: 1024px, xl: 1280px)
- [X] T007 [P] Configure PostCSS in frontend/postcss.config.mjs
- [X] T008 Create .env.example with required environment variables (NEXT_PUBLIC_API_BASE_URL, NEXT_PUBLIC_BETTER_AUTH_URL, BETTER_AUTH_SECRET, DATABASE_URL)
- [X] T009 [P] Create .gitignore with frontend-specific patterns (node_modules/, .next/, .env*, dist/, build/, *.log)
- [X] T010 Create frontend/README.md with setup instructions and environment variable documentation

**Checkpoint**: Project initialized, dependencies installed, configuration complete

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

**Acceptance**: Better Auth configured, API client ready, middleware protecting routes, TypeScript types defined

- [X] T011 Create environment variable validation in frontend/lib/env.ts with build-time checks for required variables
- [X] T012 Create TypeScript type definitions for User entity in frontend/lib/types/user.ts (User, UserSession interfaces)
- [X] T013 [P] Create TypeScript type definitions for Task entity in frontend/lib/types/task.ts (Task, CreateTaskRequest, UpdateTaskRequest interfaces)
- [X] T014 [P] Create TypeScript type definitions for API responses in frontend/lib/types/api.ts (APIError, ValidationError, AuthenticationError, etc.)
- [X] T015 Create Zod validation schemas for authentication in frontend/lib/validations/auth.ts (loginSchema, signupSchema)
- [X] T016 [P] Create Zod validation schemas for tasks in frontend/lib/validations/task.ts (createTaskSchema, updateTaskSchema)
- [X] T017 Configure Better Auth in frontend/lib/auth.ts (database connection, email/password provider, session config)
- [X] T018 Create Better Auth client in frontend/lib/auth-client.ts (createAuthClient with signIn, signUp, signOut, useSession)
- [X] T019 Create Better Auth API route handler in frontend/app/api/auth/[...all]/route.ts
- [X] T020 Implement centralized API client in frontend/lib/api-client.ts (APIClient class with request method, JWT auto-attach, error handling)
- [X] T021 Implement tasks API methods in frontend/lib/api-client.ts (list, getById, create, update, delete, toggleComplete)
- [X] T022 Create Next.js middleware for route protection in frontend/middleware.ts (check session cookie, redirect logic)
- [X] T023 [P] Create utility functions in frontend/lib/utils.ts (cn helper for Tailwind className merging)
- [X] T024 Create root layout in frontend/app/layout.tsx (html, body, font configuration, metadata)
- [X] T025 Create global styles in frontend/app/globals.css (Tailwind directives, custom CSS variables)
- [X] T026 Create root loading state in frontend/app/loading.tsx (skeleton loader)
- [X] T027 [P] Create root error boundary in frontend/app/error.tsx (error display with retry button)

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - User Registration and Login (Priority: P1) 🎯 MVP

**Goal**: Users can sign up, log in, and log out securely with Better Auth

**Independent Test**: Visit application, create account with email/password, login, verify dashboard access, logout, verify redirect to login

**Acceptance**: Signup form validates input (email, 8+ char password, password confirmation), login authenticates users, logout clears session, middleware protects routes

### Implementation for User Story 1

- [X] T028 [P] [US1] Create auth route group layout in frontend/app/(auth)/layout.tsx (minimal layout, no navigation)
- [X] T029 [P] [US1] Create LoginForm component in frontend/components/features/auth/LoginForm.tsx (Client Component with React Hook Form, Zod validation, Better Auth signIn)
- [X] T030 [P] [US1] Create SignupForm component in frontend/components/features/auth/SignupForm.tsx (Client Component with React Hook Form, Zod validation, Better Auth signUp)
- [X] T031 [US1] Create login page in frontend/app/(auth)/login/page.tsx (Server Component rendering LoginForm)
- [X] T032 [US1] Create signup page in frontend/app/(auth)/signup/page.tsx (Server Component rendering SignupForm)
- [X] T033 [US1] Create landing page in frontend/app/page.tsx (redirect to /tasks if authenticated, /login if not)
- [X] T034 [US1] Implement logout functionality in Header component (to be created in US2)

**Checkpoint**: User Story 1 complete - users can register, login, logout independently

---

## Phase 4: User Story 2 - View Task List (Priority: P1) 🎯 MVP

**Goal**: Authenticated users can view their task list with loading and empty states

**Independent Test**: Login, verify task list displays (empty state if no tasks), create tasks via API, refresh, verify tasks appear

**Acceptance**: Task list fetches from backend via API client, displays tasks in reverse chronological order, shows empty state when no tasks, loading state while fetching, error state on API failure

### Implementation for User Story 2

- [X] T035 [P] [US2] Create dashboard route group layout in frontend/app/(dashboard)/layout.tsx (with Header, navigation, user menu)
- [X] T036 [P] [US2] Create Header component in frontend/components/shared/Header.tsx (Server Component with site title, logout button)
- [X] T037 [US2] Create tasks page in frontend/app/(dashboard)/tasks/page.tsx (Server Component fetching tasks via API client, passing to TaskList)
- [X] T038 [US2] Create tasks loading state in frontend/app/(dashboard)/tasks/loading.tsx (skeleton loaders for task cards)
- [X] T039 [P] [US2] Create tasks error boundary in frontend/app/(dashboard)/tasks/error.tsx (error message with retry button)
- [X] T040 [P] [US2] Create TaskList component in frontend/components/features/tasks/TaskList.tsx (Client Component managing filter state, rendering TaskCard components)
- [X] T041 [P] [US2] Create TaskCard component in frontend/components/features/tasks/TaskCard.tsx (Server Component displaying task title, description, completion checkbox, timestamps)
- [X] T042 [US2] Create EmptyState component in frontend/components/features/tasks/EmptyState.tsx (Server Component with "No tasks yet" message and "Add Task" button)

**Checkpoint**: User Story 2 complete - users can view their task list independently

---

## Phase 5: User Story 3 - Create New Task (Priority: P1) 🎯 MVP

**Goal**: Authenticated users can create tasks with title and optional description

**Independent Test**: Navigate to /tasks, click "Add Task", enter title and description, submit, verify task appears in list

**Acceptance**: Task creation form validates title (required, max 500 chars), description (optional, max 2000 chars), submits to API, shows success toast, refreshes task list

### Implementation for User Story 3

- [X] T043 [P] [US3] Create TaskForm component in frontend/components/features/tasks/TaskForm.tsx (Client Component with React Hook Form, Zod validation, create/edit modes)
- [X] T044 [US3] Create new task page in frontend/app/(dashboard)/tasks/new/page.tsx (Server Component rendering TaskForm in create mode)
- [X] T045 [US3] Integrate toast notifications in TaskForm for success/error feedback (using shadcn/ui toast)
- [X] T046 [US3] Add "Add Task" button to Header component in frontend/components/shared/Header.tsx (link to /tasks/new)
- [X] T047 [US3] Implement form submission logic in TaskForm (call apiClient.tasks.create, router.push to /tasks, router.refresh)

**Checkpoint**: User Story 3 complete - users can create tasks independently

---

## Phase 6: User Story 4 - Mark Task as Complete/Incomplete (Priority: P2)

**Goal**: Users can toggle task completion status with optimistic UI updates

**Independent Test**: View task list, click checkbox to mark complete, verify strikethrough, uncheck to mark incomplete, refresh, verify persistence

**Acceptance**: Checkbox toggles completion immediately (optimistic UI), updates backend via API, reverts on error, persists across page refreshes, displays strikethrough for completed tasks

### Implementation for User Story 4

- [X] T048 [US4] Convert TaskCard to Client Component in frontend/components/features/tasks/TaskCard.tsx (add 'use client' directive)
- [X] T049 [US4] Implement completion toggle in TaskCard with optimistic UI (useState for local state, apiClient.tasks.toggleComplete, revert on error)
- [X] T050 [US4] Add strikethrough styling for completed tasks in TaskCard (conditional Tailwind class: line-through text-muted-foreground)
- [X] T051 [US4] Implement error handling for failed toggle updates (toast notification, state revert)

**Checkpoint**: User Story 4 complete - users can toggle task completion independently

---

## Phase 7: User Story 5 - Edit Existing Task (Priority: P2)

**Goal**: Users can edit task title and description

**Independent Test**: Click edit button on task, modify title/description, save, verify changes in list and after refresh

**Acceptance**: Edit form pre-populates current values, validates input (same rules as create), updates via API, shows success toast, returns to task list

### Implementation for User Story 5

- [X] T052 [US5] Create task detail/edit page in frontend/app/(dashboard)/tasks/[id]/page.tsx (Server Component fetching task, rendering TaskForm in edit mode)
- [X] T053 [US5] Create loading state for task edit page in frontend/app/(dashboard)/tasks/[id]/loading.tsx
- [X] T054 [P] [US5] Create error boundary for task edit page in frontend/app/(dashboard)/tasks/[id]/error.tsx
- [X] T055 [US5] Extend TaskForm to support edit mode (detect mode via props, pre-populate form, call apiClient.tasks.update)
- [X] T056 [US5] Add "Edit" button to TaskCard component (link to /tasks/[id])
- [X] T057 [US5] Implement cancel functionality in TaskForm (router.back to return to task list)

**Checkpoint**: User Story 5 complete - users can edit tasks independently

---

## Phase 8: User Story 6 - Delete Task (Priority: P2)

**Goal**: Users can delete tasks with confirmation dialog

**Independent Test**: Click delete button, confirm deletion dialog, verify task removed from list and doesn't reappear after refresh

**Acceptance**: Delete button shows confirmation dialog, deletion removes task immediately, confirms via API, shows success toast, handles errors gracefully

### Implementation for User Story 6

- [X] T058 [US6] Create TaskActions component in frontend/components/features/tasks/TaskActions.tsx (Client Component with delete button and confirmation dialog)
- [X] T059 [US6] Implement delete confirmation dialog using shadcn/ui Dialog component
- [X] T060 [US6] Implement delete API call in TaskActions (apiClient.tasks.delete, update parent state, show toast)
- [X] T061 [US6] Integrate TaskActions into TaskCard component (render delete button)
- [X] T062 [US6] Handle delete errors with error toast and keep task visible on failure

**Checkpoint**: User Story 6 complete - users can delete tasks independently

---

## Phase 9: User Story 7 - Filter Tasks by Completion Status (Priority: P3)

**Goal**: Users can filter tasks by All/Active/Completed status with URL persistence

**Independent Test**: Create mix of complete/incomplete tasks, switch filters, verify only appropriate tasks shown, refresh, verify filter persists

**Acceptance**: Filter component with All/Active/Completed buttons, filters applied client-side, selection stored in URL query params, persists across page refreshes

### Implementation for User Story 7

- [X] T063 [P] [US7] Create TaskFilters component in frontend/components/features/tasks/TaskFilters.tsx (Client Component with filter buttons and count badges)
- [X] T064 [US7] Implement filter state management in TaskList component (useState for filter, read from URL searchParams)
- [X] T065 [US7] Implement client-side filtering logic in TaskList (filter tasks array based on completed status)
- [X] T066 [US7] Persist filter selection to URL query params (useRouter, router.push with ?filter= param)
- [X] T067 [US7] Update EmptyState component to show context-aware messages ("No active tasks. Great work!" for active filter)
- [X] T068 [US7] Implement dynamic filter on toggle (when task marked complete, remove from active view without refresh)

**Checkpoint**: User Story 7 complete - users can filter tasks independently

---

## Phase 10: User Story 8 - Responsive Mobile Experience (Priority: P2)

**Goal**: Application works seamlessly on mobile, tablet, and desktop devices

**Independent Test**: Access application on various screen sizes (320px phone, 768px tablet, 1280px desktop), perform all actions, verify layouts adapt

**Acceptance**: Mobile-first responsive design, touch targets 44x44px minimum, no horizontal scroll, layouts adapt to breakpoints (sm, md, lg, xl)

### Implementation for User Story 8

- [X] T069 [P] [US8] Apply mobile-first responsive layout to LoginForm (full-width on mobile, max-w-md on desktop)
- [X] T070 [P] [US8] Apply mobile-first responsive layout to SignupForm (full-width on mobile, max-w-md on desktop)
- [X] T071 [P] [US8] Apply mobile-first responsive layout to Header (hamburger menu on mobile if needed, full nav on desktop)
- [X] T072 [US8] Apply mobile-first responsive layout to TaskList (single column on mobile, grid on tablet/desktop)
- [X] T073 [US8] Apply mobile-first responsive layout to TaskCard (full-width on mobile, touch-friendly buttons 44x44px minimum)
- [X] T074 [US8] Apply mobile-first responsive layout to TaskForm (full-screen overlay on mobile, modal on desktop)
- [X] T075 [US8] Ensure all interactive elements meet 44x44px touch target minimum (buttons, checkboxes, links)
- [X] T076 [US8] Add container max-width constraint in dashboard layout (max-w-4xl for comfortable reading on large screens)
- [X] T077 [US8] Test and verify responsive behavior across breakpoints (320px, 640px, 768px, 1024px, 1280px)

**Checkpoint**: User Story 8 complete - application fully responsive across all devices

---

## Phase 11: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final quality checks

**Acceptance**: Accessibility verified, performance optimized, documentation complete

- [X] T078 [P] Implement keyboard navigation support across all interactive elements (Tab, Enter, Escape, Arrow keys)
- [X] T079 [P] Add ARIA labels and descriptions to all form inputs and buttons (aria-label, aria-describedby, role attributes)
- [X] T080 [P] Verify color contrast meets WCAG 2.1 Level AA (4.5:1 for normal text, 3:1 for large text)
- [X] T081 [P] Add semantic HTML structure (header, main, nav, section, article tags) across all pages
- [X] T082 [P] Implement focus visible indicators for keyboard navigation (Tailwind focus:ring-2 focus:ring-primary)
- [X] T083 [P] Add loading skeletons for better perceived performance (replace loading.tsx with detailed skeletons)
- [X] T084 [P] Optimize Tailwind CSS output (purge unused styles, minify in production)
- [X] T085 [P] Configure Next.js for production build (enable compression, optimize images if added)
- [X] T086 [P] Create deployment documentation in frontend/README.md (build instructions, environment variables, deployment checklist)
- [X] T087 [P] Verify all environment variables are documented in .env.example
- [X] T088 Run quickstart.md validation scenarios (manual test: signup → login → create task → edit → toggle → delete → logout)
- [X] T089 Verify all constitutional principles are followed (App Router, Server Components default, Better Auth, centralized API client, Tailwind CSS, TypeScript strict)
- [X] T090 Create production .env.example with all required variables for deployment

**Checkpoint**: Polish complete - application production-ready

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-10)**: All depend on Foundational phase completion
  - User stories can proceed in parallel (if staffed)
  - Or sequentially in priority order: US1 → US2 → US3 → US4 → US5 → US6 → US7 → US8
- **Polish (Phase 11)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories (except Header created in parallel)
- **User Story 3 (P1)**: Depends on US2 (needs Header for "Add Task" button) - Otherwise independent
- **User Story 4 (P2)**: Depends on US2 (needs TaskCard) - Modifies TaskCard to add toggle
- **User Story 5 (P2)**: Depends on US3 (reuses TaskForm) - Extends TaskForm for edit mode
- **User Story 6 (P2)**: Depends on US2 (needs TaskCard) - Adds delete functionality to TaskCard
- **User Story 7 (P3)**: Depends on US2 (needs TaskList) - Extends TaskList with filtering
- **User Story 8 (P2)**: Can be done in parallel with other stories (applies responsive CSS to existing components)

### Within Each User Story

- Tasks marked [P] can run in parallel (different files)
- Sequential tasks depend on previous task completion
- Server Components before Client Components (data flow)
- Core components before integration

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T003, T004, T006, T007, T009)
- All Foundational tasks marked [P] can run in parallel (T013, T014, T016, T023, T027)
- User Story 1: T028, T029, T030 can run in parallel (different files)
- User Story 2: T035, T036, T039, T040, T041 can run in parallel (different files)
- User Story 3: T043 can be started before T044-T047 (form component independent)
- User Story 5: T053, T054 can run in parallel
- User Story 7: T063 can be started before T064 (component independent)
- User Story 8: T069, T070, T071, T072, T073, T074 can all run in parallel (different files)
- Polish phase: T078, T079, T080, T081, T082, T083, T084, T085, T086, T087 can all run in parallel

---

## Parallel Example: Foundational Phase

```bash
# Launch all type definitions together:
Task T012: "Create TypeScript type definitions for User entity in frontend/lib/types/user.ts"
Task T013: "Create TypeScript type definitions for Task entity in frontend/lib/types/task.ts"
Task T014: "Create TypeScript type definitions for API responses in frontend/lib/types/api.ts"

# Launch all Zod schemas together:
Task T015: "Create Zod validation schemas for authentication in frontend/lib/validations/auth.ts"
Task T016: "Create Zod validation schemas for tasks in frontend/lib/validations/task.ts"

# Launch utility and UI components together:
Task T023: "Create utility functions in frontend/lib/utils.ts"
Task T027: "Create root error boundary in frontend/app/error.tsx"
```

---

## Implementation Strategy

### MVP First (User Stories 1, 2, 3 Only - P1 Priority)

1. Complete Phase 1: Setup (T001-T010)
2. Complete Phase 2: Foundational (T011-T027) - CRITICAL
3. Complete Phase 3: User Story 1 - Authentication (T028-T034)
4. Complete Phase 4: User Story 2 - View Tasks (T035-T042)
5. Complete Phase 5: User Story 3 - Create Tasks (T043-T047)
6. **STOP and VALIDATE**: Test MVP independently (signup → login → view → create → logout)
7. Deploy/demo MVP if ready

**MVP Acceptance**: Users can register, login, view tasks, create tasks, and logout

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (Authentication working)
3. Add User Story 2 → Test independently → Deploy/Demo (Can view tasks)
4. Add User Story 3 → Test independently → Deploy/Demo (MVP: Full task creation!)
5. Add User Story 4 → Test independently → Deploy/Demo (Task completion)
6. Add User Story 5 → Test independently → Deploy/Demo (Task editing)
7. Add User Story 6 → Test independently → Deploy/Demo (Task deletion)
8. Add User Story 7 → Test independently → Deploy/Demo (Task filtering)
9. Add User Story 8 → Test independently → Deploy/Demo (Responsive design)
10. Complete Polish → Final validation → Production deployment

Each story adds value without breaking previous stories.

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (T001-T027)
2. Once Foundational is done:
   - Developer A: User Story 1 (T028-T034)
   - Developer B: User Story 2 (T035-T042) - starts in parallel with US1
   - Wait for US1, US2 completion
   - Developer A: User Story 3 (T043-T047) - depends on US2 Header
   - Developer C: User Story 4 (T048-T051) - depends on US2 TaskCard
   - Developer D: User Story 5 (T052-T057) - depends on US3 TaskForm
   - Developer E: User Story 6 (T058-T062) - depends on US2 TaskCard
   - Developer F: User Story 7 (T063-T068) - depends on US2 TaskList
   - Developer G: User Story 8 (T069-T077) - can run in parallel once components exist
3. Stories complete and integrate independently

---

## Task Summary

**Total Tasks**: 90 tasks
- Phase 1 (Setup): 10 tasks (T001-T010)
- Phase 2 (Foundational): 17 tasks (T011-T027)
- Phase 3 (US1 - Auth): 7 tasks (T028-T034)
- Phase 4 (US2 - View): 8 tasks (T035-T042)
- Phase 5 (US3 - Create): 5 tasks (T043-T047)
- Phase 6 (US4 - Toggle): 4 tasks (T048-T051)
- Phase 7 (US5 - Edit): 6 tasks (T052-T057)
- Phase 8 (US6 - Delete): 5 tasks (T058-T062)
- Phase 9 (US7 - Filter): 6 tasks (T063-T068)
- Phase 10 (US8 - Responsive): 9 tasks (T069-T077)
- Phase 11 (Polish): 13 tasks (T078-T090)

**Parallel Tasks**: 36 tasks marked [P] can run in parallel with others

**User Story Breakdown**:
- US1 (P1): 7 tasks - Authentication foundation
- US2 (P1): 8 tasks - Core task viewing
- US3 (P1): 5 tasks - Task creation
- US4 (P2): 4 tasks - Completion toggle
- US5 (P2): 6 tasks - Task editing
- US6 (P2): 5 tasks - Task deletion
- US7 (P3): 6 tasks - Filtering
- US8 (P2): 9 tasks - Responsive design

**MVP Scope** (US1 + US2 + US3): 20 implementation tasks (T028-T047) + 27 foundational tasks = 47 tasks total

**Independent Test Criteria Met**: Each user story has clear independent test description

---

## Notes

- All tasks follow checklist format: `- [ ] [TaskID] [P?] [Story?] Description with file path`
- [P] tasks = different files, no dependencies, can run in parallel
- [Story] label (US1-US8) maps task to specific user story for traceability
- Each user story is independently completable and testable
- File paths are explicit for every task
- Tasks reference constitutional principles: App Router, Server Components default, Better Auth, centralized API client
- No test tasks included (testing strategy defined but tests not explicitly requested in spec)
- Commit after each task or logical group of [P] tasks
- Stop at any checkpoint to validate story independently
- Avoid cross-story dependencies that break independence
