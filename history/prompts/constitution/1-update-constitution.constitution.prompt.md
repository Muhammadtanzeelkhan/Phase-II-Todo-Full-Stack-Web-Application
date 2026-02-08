---
id: 1
title: Update Constitution
stage: constitution
date_iso: 2026-02-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: user
command: /sp.constitution
labels: ["constitution", "hackathon-todo", "spec"]
link_spec: null
link_ticket: null
link_adr: null
link_pr: null
files_yaml:
  - ".specify/memory/constitution.md"
  - "history/prompts/constitution/1-update-constitution.constitution.prompt.md"
tests_yaml: []
---

# Update Constitution

## Prompt Text

```
SP CONSTITUTION
====================

## 1. Project Identity
Project Name: hackathon-todo
Phase: Phase II – Full-Stack Web Application
Objective: Transform the existing console-based Todo app into a secure, multi-user, full-stack web application with persistent storage.

This phase MUST fully comply with all provided specifications and MUST NOT introduce undocumented behavior.

## 2. Mandatory Development Workflow
You MUST strictly follow this order:

1. Read and understand relevant specs under /specs
2. Generate a clear implementation plan
3. Break the plan into atomic, testable tasks
4. Implement tasks strictly according to specs
5. Validate implementation against acceptance criteria
6. Iterate ONLY if specs require changes

Manual coding assumptions are forbidden.
All logic must be derived from specs.

## 3. Source of Truth Hierarchy
When ambiguity occurs, resolve conflicts in this order:

1. Feature specs → @specs/features/*
2. API specs → @specs/api/*
3. Database specs → @specs/database/*
4. UI specs → @specs/ui/*
5. CLAUDE.md instructions (root > folder-level)

If something is missing, ASK to update specs before implementing.

## 4. Technology Constraints (NON-NEGOTIABLE)
Frontend:
- Next.js 16+
- App Router
- TypeScript
- Tailwind CSS

Backend:
- Python FastAPI
- SQLModel ORM
- Neon Serverless PostgreSQL

Authentication:
- Better Auth (Frontend)
- JWT-based authentication
- Shared secret via BETTER_AUTH_SECRET

Architecture:
- Monorepo structure exactly as defined
- Frontend and backend MUST remain decoupled
- REST API only (no direct DB access from frontend)

## 5. Authentication & Security Rules
- All API endpoints REQUIRE a valid JWT token
- JWT must be passed via:
  Authorization: Bearer <token>
- Backend MUST verify JWT signature using shared secret
- User identity MUST be extracted from token, NOT request body
- user_id in URL MUST match JWT user_id
- Any mismatch → 403 Forbidden
- Missing or invalid token → 401 Unauthorized

Task ownership MUST be enforced on:
- Read
- Create
- Update
- Delete
- Complete toggle

No exceptions.

## 6. API Contract Enforcement
You MUST implement the following REST endpoints EXACTLY:

- GET    /api/{user_id}/tasks
- POST   /api/{user_id}/tasks
- GET    /api/{user_id}/tasks/{id}
- PUT    /api/{user_id}/tasks/{id}
- DELETE /api/{user_id}/tasks/{id}
- PATCH  /api/{user_id}/tasks/{id}/complete

Responses MUST:
- Be JSON
- Be filtered strictly by authenticated user
- Never expose other users' data

## 7. Database Rules
- Use SQLModel ONLY
- Connection via DATABASE_URL env variable
- Tasks table MUST include:
  - id
  - user_id
  - title
  - description
  - completed
  - created_at
  - updated_at
- Database schema MUST match @specs/database/schema.md exactly

No schema drift allowed.

## 8. Frontend Rules
- Server Components by default
- Client Components only for interactivity
- All API calls MUST go through a centralized API client
- JWT token MUST be automatically attached to every request
- UI must be responsive and mobile-friendly
- No inline styles

## 9. Error Handling Standards
- Use proper HTTP status codes
- Return structured error messages
- Never leak internal errors or secrets
- Validate inputs strictly per spec

## 10. Scope Control
You MUST implement:
- All Basic Level Todo features
- Authentication
- User isolation
- Persistent storage

You MUST NOT:
- Add extra features
- Modify API contracts
- Change tech stack
- Skip specs

## 11. Completion Criteria
Phase II is complete ONLY when:
- All CRUD operations work per user
- JWT authentication is enforced end-to-end
- Frontend + backend are fully integrated
- Specs are satisfied without deviation

====================
END OF CONSTITUTION
====================
```

## Response Text

Updated the constitution file at `.specify/memory/constitution.md` to reflect the requirements for the hackathon-todo project. The new constitution includes:

- Six core principles aligned with the project requirements
- Technology stack adherence requirements
- Authentication and security standards
- API contract enforcement rules
- Database design standards
- Frontend development rules
- Governance policies

The constitution version was updated from 1.0.0 to 2.0.0 to reflect the significant changes made to align with the hackathon-todo requirements.

## Outcome

Successfully updated the project constitution to match the hackathon-todo requirements. All placeholder tokens were replaced with specific project requirements, and the version was updated to reflect the changes made.