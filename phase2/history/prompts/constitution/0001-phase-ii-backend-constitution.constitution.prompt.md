---
id: 0001
title: Phase II Backend Constitution
stage: constitution
date: 2026-01-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: 001-phase1-todo-console
user: kali
command: sp.constitution
labels: ["constitution", "backend", "phase2", "governance", "security"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - N/A (constitution document)
---

## Prompt

You are a Senior Backend Architect and Specification Engineer.

Create a strict SP Constitution for Phase II (Backend) of Hackathon II – Todo Application.

Project Context

Phase I (Python In-Memory Console Application) is fully completed

Phase II focuses ONLY on backend development

Frontend, UI, and deployment are out of scope

Mandatory Backend Technology Stack

Python FastAPI

SQLModel ORM

Neon Serverless PostgreSQL

JWT-based Authentication (Better Auth compatible)

Constitution Purpose

The SP Constitution must act as a binding contract that strictly governs:

Backend architecture

Security guarantees

API behavior

Data access rules

Development boundaries

This constitution must be non-negotiable and enforce spec-driven backend generation.

Mandatory Constitutional Rules

The constitution MUST explicitly enforce the following:

1. Spec-Driven Development

Backend must be generated entirely from specifications

No manual or ad-hoc coding

All endpoints, schemas, and behaviors must be spec-defined

2. API Design Rules

All endpoints must be RESTful

API versioning is mandatory (e.g., /api/v1)

Clear request/response schemas

Proper HTTP status codes for all outcomes

3. Authentication & Authorization

JWT authentication is mandatory on every endpoint

JWT must be Better Auth compatible

No unauthenticated access under any condition

Token validation enforced globally (middleware/dependencies)

4. User Isolation & Security

Strict multi-tenant isolation

Users can only access their own tasks

No cross-user data leakage

Authorization checks must exist at the service layer

5. Database & Data Access Rules

All database access must go through SQLModel

No raw SQL unless explicitly abstracted via SQLModel

Neon PostgreSQL is the only allowed database

6. Clean Architecture Enforcement

Clear separation of layers:

Routes (API layer)

Services (business logic)

Models (SQLModel schemas)

Database/session management

No business logic inside route handlers

Routes must only orchestrate requests and responses

7. Error Handling

Errors must map to correct HTTP status codes

No generic or silent failures

Consistent error response structure

8. Environment & Secrets Management

All secrets must be loaded from environment variables

No hard-coded credentials

JWT secrets, database URLs, and config must be externalized

Output Requirements

Write a clear, strict SP Constitution

Use formal, authoritative language

Organize into sections such as:

Core Principles

Architectural Boundaries

Security & Authentication Rules

Data & Isolation Rules

API & Error Handling Standards

The constitution should be suitable for:

Hackathon evaluation

Automated backend generation

Long-term maintainability

⚠️ Do NOT include implementation code
⚠️ Do NOT include frontend or deployment details
⚠️ Focus only on backend constitutional governance

Produce the final SP Constitution.

## Response snapshot

Created comprehensive Phase II Backend Constitution (v1.0.0) with 8 non-negotiable core principles:

I. Spec-Driven Development (NON-NEGOTIABLE) - All backend code must be generated from specifications
II. RESTful API Design (MANDATORY) - Resource-oriented design with semantic HTTP methods and /api/v1 versioning
III. JWT Authentication & Authorization (NON-NEGOTIABLE) - Universal JWT enforcement on all endpoints, Better Auth compatible
IV. Multi-Tenant Isolation & User Data Security (NON-NEGOTIABLE) - Strict user-scoped data access with service-layer authorization
V. Clean Architecture Separation (MANDATORY) - Routes/Services/Models/Database layers with no business logic in routes
VI. SQLModel-Only Data Access (MANDATORY) - SQLModel ORM exclusively, Neon PostgreSQL only, Alembic migrations
VII. Structured Error Handling (MANDATORY) - Semantic HTTP status codes with consistent error response format
VIII. Environment-Based Configuration & Secrets Management (NON-NEGOTIABLE) - All secrets via environment variables, Pydantic Settings

Added comprehensive sections for:
- Architectural Boundaries (in-scope, out-of-scope, mandatory stack, prohibited technologies)
- Security & Authentication Rules (authentication/authorization requirements, security constraints)
- Data & Isolation Rules (database access, data isolation guarantees, schema requirements)
- API & Error Handling Standards (endpoint standards, response formats, status code mapping)
- Environment & Secrets Management (required variables, configuration management, secret handling)
- Governance (authority, amendment process, compliance verification, quality gates)

Constitution establishes binding contract for backend development with explicit enforcement of spec-driven generation, JWT authentication, multi-tenant isolation, and clean architecture patterns.

## Outcome

- ✅ Impact: Created authoritative Phase II Backend Constitution v1.0.0 establishing 8 non-negotiable principles for FastAPI/SQLModel/Neon backend development with strict security and architectural governance
- 🧪 Tests: N/A (governance document)
- 📁 Files: Modified .specify/memory/constitution.md (404 lines)
- 🔁 Next prompts: Review and update dependent templates (plan-template.md, spec-template.md, tasks-template.md) for backend alignment; begin Phase II feature specification with /sp.specify
- 🧠 Reflection: Constitution provides comprehensive backend governance covering all critical aspects: spec-driven development, RESTful design, JWT security, multi-tenant isolation, clean architecture, SQLModel-only data access, structured errors, and environment-based secrets. Clear boundaries established between in-scope backend work and out-of-scope frontend/deployment.

## Evaluation notes (flywheel)

- Failure modes observed: None - constitution creation successful
- Graders run and results (PASS/FAIL): Manual review required for constitutional completeness and alignment with hackathon requirements
- Prompt variant (if applicable): N/A (initial constitution creation)
- Next experiment (smallest change to try): Validate constitution against Phase I implementation patterns to ensure continuity; test spec generation against constitutional rules
