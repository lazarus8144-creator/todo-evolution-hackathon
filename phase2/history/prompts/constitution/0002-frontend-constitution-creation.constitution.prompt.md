---
id: 0002
title: Frontend Constitution Creation
stage: constitution
date: 2026-01-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: 002-phase2-backend-api
user: kali
command: /sp.constitution
labels: ["frontend", "nextjs", "typescript", "tailwind", "better-auth", "constitution"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution-frontend.md
  - CLAUDE.md
tests:
  - No tests (constitution document)
---

## Prompt

Create sp constitution for Phase II Frontend of Hackathon II Todo App.

Context:
- Phase I (Console App) is completed.
- Phase II backend (FastAPI + SQLModel + JWT) is either completed or in progress.
- This constitution applies ONLY to the frontend.

Frontend stack (non-negotiable):
- Next.js 16+ with App Router
- TypeScript
- Tailwind CSS
- Better Auth for authentication
- REST API communication with backend

Constitution rules:
- Frontend must be fully spec-driven (no manual coding).
- App Router must be used (no Pages Router).
- Server Components by default; Client Components only when required.
- All API calls must go through a centralized API client.
- JWT must be attached to every backend request.
- Authentication state must be handled via Better Auth.
- No business logic in UI components.
- Clean CRUD UX with accessibility and responsiveness.
- Error states and loading states are mandatory.
- Environment variables must be used for API URLs and secrets.

Output:
- A strict sp constitution defining frontend principles, constraints, architecture boundaries, and coding standards.

## Response snapshot

Successfully created comprehensive Frontend Constitution (v1.0.0) for Phase II Frontend development.

**Constitution Structure:**

**8 Core Principles:**
1. **Spec-Driven Development (NON-NEGOTIABLE)** - All frontend code generated from specifications
2. **Next.js App Router Architecture (MANDATORY)** - App Router only, Server Components default
3. **TypeScript-First Development (NON-NEGOTIABLE)** - Strict typing, no `any` types
4. **Centralized API Client Architecture (MANDATORY)** - All backend calls through API client
5. **Better Auth Integration (NON-NEGOTIABLE)** - Authentication handled exclusively by Better Auth
6. **Clean Component Architecture (MANDATORY)** - UI/business logic separation, hooks/utilities
7. **Tailwind CSS Styling (MANDATORY)** - Utility-first styling, no CSS-in-JS
8. **Environment-Based Configuration (NON-NEGOTIABLE)** - All config via environment variables

**Key Architectural Boundaries:**
- In Scope: Task management UI, authentication flows, CRUD interfaces, responsive design, accessibility
- Out of Scope: Backend API, database, JWT generation, mobile apps, real-time features
- Mandatory Stack: Next.js 16+, TypeScript 5+, Tailwind CSS 4+, Better Auth
- Prohibited: Pages Router, JavaScript files, CSS-in-JS, custom auth, jQuery, class components

**Authentication & API Integration Rules:**
- Better Auth for all authentication flows
- JWT tokens in httpOnly cookies (secure storage)
- Centralized API client with automatic token attachment
- Type-safe API methods with backend contract compliance
- Consistent error handling (401 → redirect, network errors → user-friendly messages)

**Component & State Management:**
- Server Components by default (data fetching, static content)
- Client Components only when needed (event handlers, hooks, browser APIs)
- State: Local (useState), Form (React Hook Form), Server (Server Components), URL (searchParams)
- Avoid global state; use Server Components or props
- Better Auth hooks for authentication state only

**UI/UX Standards:**
- WCAG 2.1 Level AA accessibility (keyboard access, contrast, semantic HTML, alt text)
- Mobile-first responsive design (sm, md, lg, xl breakpoints)
- Loading states (loading.tsx) and error boundaries (error.tsx) mandatory for all routes
- User feedback: success confirmations, deletion confirmations, inline validation
- Empty states, skeleton screens, retry buttons for better UX

**Environment Variables:**
```
NEXT_PUBLIC_API_BASE_URL - Backend API endpoint
NEXT_PUBLIC_BETTER_AUTH_URL - Better Auth endpoint
BETTER_AUTH_SECRET - Server-side secret
```

**Governance:**
- Constitution is binding and supersedes all other practices
- Version 1.0.0 (MAJOR - initial frontend governance)
- Amendments require rationale, impact analysis, stakeholder approval
- Compliance checklist required for all PRs
- Coordination with backend constitution for API contracts

**Files Created/Modified:**
- `.specify/memory/constitution-frontend.md` - New frontend constitution (404 lines)
- `CLAUDE.md` - Updated to reference both backend and frontend constitutions

**Coordination Points with Backend:**
- API contracts must be agreed between frontend/backend
- TypeScript interfaces must match backend response schemas
- Error codes and messages must be coordinated
- JWT format and expiration must be compatible
- CORS must allow frontend origin

## Outcome

- ✅ Impact: Established comprehensive governance framework for Phase II Frontend development with 8 non-negotiable principles
- 🧪 Tests: N/A (constitution document, not code)
- 📁 Files: Created constitution-frontend.md (404 lines), updated CLAUDE.md
- 🔁 Next prompts: Begin Phase II Frontend specification with `/sp.specify` for feature "003-phase2-frontend" → Follow with `/sp.plan` and `/sp.tasks`
- 🧠 Reflection: Frontend constitution complements existing backend constitution. Together they provide complete governance for Phase II full-stack development. Clear boundaries prevent overlap and ensure consistency.

## Evaluation notes (flywheel)

- Failure modes observed: None - constitution created successfully with clear principles
- Graders run and results (PASS/FAIL): Manual validation - PASS (8 principles defined, architectural boundaries clear, coordination with backend specified)
- Prompt variant (if applicable): Standard /sp.constitution workflow with frontend-specific requirements
- Next experiment (smallest change to try): Create Phase II Frontend feature specification using this constitution as foundation
