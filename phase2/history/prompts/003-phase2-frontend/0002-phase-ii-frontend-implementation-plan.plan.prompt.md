---
id: 0002
title: Phase II Frontend Implementation Plan
stage: plan
date: 2026-01-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: 003-phase2-frontend
branch: 003-phase2-frontend
user: kali
command: /sp.plan
labels: ["frontend", "nextjs", "typescript", "better-auth", "tailwind", "architecture", "planning"]
links:
  spec: specs/003-phase2-frontend/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-phase2-frontend/plan.md
  - specs/003-phase2-frontend/research.md
  - specs/003-phase2-frontend/data-model.md
  - specs/003-phase2-frontend/contracts/backend-api.yaml
  - specs/003-phase2-frontend/quickstart.md
  - CLAUDE.md
tests:
  - No tests (planning document)
---

## Prompt

Generate sp plan for Phase II Frontend based on approved sp constitution and sp specify.

Context:
- Next.js App Router
- TypeScript + Tailwind
- Better Auth for auth
- REST API backend with JWT

Plan must include:
- App Router folder structure
- Public vs protected routes
- Authentication flow (login, logout, session)
- API client design
- State management approach
- Component hierarchy
- Server vs client component usage
- Error and loading handling strategy

## Response snapshot

Successfully generated comprehensive Phase II Frontend implementation plan with complete architecture, component hierarchy, and integration strategy.

**Plan Structure:**

**Phase 0: Research & Technical Decisions** (Complete)
- 12 key technical decisions documented with rationale and alternatives
- Next.js App Router: Server Components default, Client Components for interactivity
- Better Auth: httpOnly cookies, JWT token management, session handling
- API Client: Centralized `lib/api-client.ts` with automatic JWT attachment
- State Management: Server Components + local state (no global state library)
- Forms: React Hook Form + Zod validation
- UI Components: shadcn/ui (Radix UI + Tailwind CSS)
- Styling: Tailwind CSS mobile-first responsive design
- Testing: Vitest + RTL + Playwright (80%+ coverage goal)
- Error Handling: Layered (network, component, route)
- Accessibility: WCAG 2.1 Level AA compliance
- Performance: <1.5s FCP, <3s TTI, 60fps interactions

**Phase 1: Design & Contracts** (Complete)
- **Data Model**: 2 core entities (User, Task), 8 DTOs, 4 UI state models
  - TypeScript interfaces with strict typing (no `any`)
  - Zod schemas for all forms (client-side validation)
  - Type guards for runtime validation
  - State management strategy (Server Components eliminate global state)
- **API Contracts**: OpenAPI 3.1 spec (`contracts/backend-api.yaml`)
  - 9 REST endpoints (auth + tasks CRUD)
  - JWT Bearer authentication
  - Error response formats (401, 403, 404, 500)
  - Request/response schemas
- **Quickstart**: 4 integration scenarios with code examples
  - User authentication flow (Better Auth setup)
  - Centralized API client implementation
  - Task list with Server Components
  - Task creation form with validation

**Phase 2: Architecture & Design** (Complete)
- **Component Hierarchy**: 3-tier structure
  - Route groups: `(auth)` public, `(dashboard)` protected
  - Server Components: data fetching, static content (TaskList, Header, EmptyState)
  - Client Components: forms, interactivity (TaskForm, LoginForm, TaskCard)
  - Hybrid pattern: Server wraps Client, passes data as props
- **Authentication Flow**: 3 flows documented
  - Login flow (10 steps: visit → submit → Better Auth → JWT → cookie → redirect)
  - Protected route access (5 steps: middleware → cookie check → redirect/proceed)
  - Session expiration (5 steps: JWT expires → 401 → redirect → re-login → redirect back)
- **Data Flow Patterns**: 3 patterns with code examples
  - Server Component data fetching (async fetch in Server Component)
  - Client Component mutations (form submit → API call → router.refresh())
  - Optimistic UI updates (immediate UI change → API call → revert on error)
- **State Management**: No global state library
  - Authentication: Better Auth hooks (`useSession()`)
  - Server Data: Server Components (fetch + props)
  - Local UI: `useState` (form inputs, modals)
  - Shareable Filters: URL searchParams (`?filter=active`)
  - Forms: React Hook Form
- **API Integration**: Centralized architecture
  - Single API client class with typed methods
  - Automatic JWT attachment from Better Auth session
  - Error handling (401 → redirect, 400 → field errors, 500 → user message)
  - Type safety (all responses typed, Zod validation)
- **Error Handling**: 3-layer strategy
  - Network layer: API client catches fetch errors, handles 401, transforms errors
  - Component layer: try/catch, toast notifications, optimistic revert
  - Route layer: error.tsx boundaries, loading.tsx states
- **Responsive Design**: Mobile-first Tailwind
  - Breakpoints: sm (640px), md (768px), lg (1024px), xl (1280px)
  - Touch targets: 44x44px minimum (WCAG AA)
  - Container max width: 1024px for readability
- **Accessibility**: WCAG 2.1 Level AA compliance
  - Semantic HTML (main, header, section, article)
  - Keyboard navigation (all interactive elements focusable)
  - ARIA attributes (aria-label, aria-describedby, role="alert")
  - Color contrast: 4.5:1 normal text, 3:1 large text
  - Form labels (all inputs have associated labels)
- **Performance**: Optimization strategy
  - Server Components reduce bundle 40-60%
  - Code splitting (automatic with App Router)
  - Streaming (React Suspense)
  - Targets: <1.5s FCP, <3s TTI, 60fps, 1000+ tasks
- **Testing Strategy**: 3-tier testing
  - Unit: Vitest + RTL (80%+ coverage on business logic)
  - Integration: RTL (key user flows)
  - E2E: Playwright (critical paths only)
  - Accessibility: jest-axe (all components)

**Implementation Phases** (7 phases, suggested order):
1. **Foundation (P1 MVP)**: Signup, login, task list view, empty state
2. **Task Creation (P1 MVP)**: Create task form, validation, API integration
3. **Task Management (P2)**: Toggle, edit, delete tasks
4. **Filtering & UX (P3)**: Filters (All/Active/Completed), URL state, sorting
5. **Responsive & A11y (P2)**: Mobile layouts, touch targets, WCAG audit
6. **Testing (Post-MVP)**: Unit/integration/E2E tests, accessibility tests
7. **Deployment (Final)**: Production deploy, CORS config, documentation

**Project Structure**:
- `frontend/app/` - Next.js App Router
  - `(auth)/` - Public routes (login, signup)
  - `(dashboard)/` - Protected routes (tasks)
  - `api/auth/` - Better Auth API routes
- `frontend/components/` - React components
  - `ui/` - shadcn/ui base components
  - `features/` - Domain components (auth, tasks)
  - `shared/` - Shared components (Header, Footer)
- `frontend/lib/` - Utilities
  - `api-client.ts` - Centralized API client (MANDATORY)
  - `auth.ts` - Better Auth configuration
  - `types/` - TypeScript interfaces
- `frontend/hooks/` - Custom React hooks
- `frontend/middleware.ts` - Route protection

**Constitutional Compliance**: ✅ ALL GATES PASS
- Re-validated all 8 constitutional principles after design phase
- No violations detected
- Design aligns with all mandatory requirements

**Dependencies**: 5 coordination points
1. Phase II Backend API running at `API_BASE_URL`
2. PostgreSQL database for Better Auth tables
3. CORS configuration (backend allows frontend origin)
4. JWT token format (Better Auth compatible)
5. API contract alignment (endpoints match `contracts/backend-api.yaml`)

**Success Metrics**: 10 measurable outcomes
- Development: 80%+ coverage, 90+ Lighthouse, zero constitutional violations
- User: <60s signup, <2s task creation, <1.5s list load, mobile functional, WCAG AA, 100+ tasks performant

**Risks & Mitigation**: 6 risks identified
- Better Auth complexity (mitigate: start simple)
- Backend API not ready (mitigate: mock API client)
- CORS issues (mitigate: test early, coordinate)
- Session expiration UX (mitigate: clear messaging, preserve redirect)
- Performance with 1000+ tasks (mitigate: test early, pagination if needed)
- Accessibility violations (mitigate: shadcn/ui, jest-axe, screen reader testing)

**Artifacts Generated**:
1. `plan.md` (662 lines) - Complete architecture, component hierarchy, data flow, 7 implementation phases
2. `research.md` (12 technical decisions with rationale, alternatives, implementation notes)
3. `data-model.md` (Entities, DTOs, validation schemas, state management, type guards)
4. `contracts/backend-api.yaml` (OpenAPI 3.1 spec: 9 endpoints, auth, error responses)
5. `quickstart.md` (4 integration scenarios with code examples)
6. `CLAUDE.md` updated (added frontend technologies to agent context)

## Outcome

- ✅ Impact: Created comprehensive implementation plan with complete Next.js App Router architecture, Better Auth integration, centralized API client design, Server/Client component strategy, and 7-phase implementation roadmap
- 🧪 Tests: N/A (planning document, testing strategy defined in plan)
- 📁 Files: Created plan.md, research.md, data-model.md, contracts/backend-api.yaml, quickstart.md; updated CLAUDE.md
- 🔁 Next prompts: Ready for `/sp.tasks` to generate actionable task breakdown for implementation (47 tasks across 7 phases)
- 🧠 Reflection: Plan establishes clear architecture prioritizing Server Components for performance (40-60% bundle reduction), Better Auth for secure authentication (httpOnly cookies), and centralized API client for type safety. Constitutional compliance verified - all 8 gates pass. Implementation phases ordered for incremental value delivery (P1 MVP → P2 features → P3 enhancements). Dependencies on backend team documented (CORS, API contracts, JWT format).

## Evaluation notes (flywheel)

- Failure modes observed: None - planning completed successfully with all constitutional gates passing
- Graders run and results (PASS/FAIL): Manual validation - PASS (all 8 constitutional principles validated, 662-line plan with complete architecture, 12 technical decisions researched, 5 artifacts generated)
- Prompt variant (if applicable): Standard /sp.plan workflow with frontend-specific architecture (Next.js App Router, Better Auth, shadcn/ui)
- Next experiment (smallest change to try): Execute `/sp.tasks` to break down implementation into actionable tasks, then begin Phase 1 (Foundation) with project setup and Better Auth integration
