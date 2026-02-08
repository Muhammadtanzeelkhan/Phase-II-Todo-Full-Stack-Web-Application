<!--
Sync Impact Report:
- Version change: 1.0.0 → 2.0.0
- Modified principles: All principles revised to match hackathon-todo requirements
- Added sections: Technology Stack, Authentication & Security, API Contract, Database Design, Frontend Rules
- Removed sections: None
- Templates requiring updates: ✅ .specify/templates/plan-template.md, ✅ .specify/templates/spec-template.md, ✅ .specify/templates/tasks-template.md
- Follow-up TODOs: None
-->

# hackathon-todo Constitution
<!-- Spec Constitution for Hackathon II Todo App -->

## Core Principles

### I. Spec-First Development
Spec-First Development: Every feature starts with a clear, measurable specification; Specifications must be testable and verifiable; Clear acceptance criteria required before implementation. All functionality must be derived from the official specifications located in @specs/* directories, not from assumptions or ad-hoc implementations.

### II. Technology Stack Adherence
Technology Stack Adherence: Must use Next.js 16+, FastAPI, SQLModel, Neon PostgreSQL, and Better Auth as specified. No alternative technologies or frameworks are allowed. All architecture must follow the predetermined stack without deviations or additions.

### III. Test-First (NON-NEGOTIABLE)
Test-First (NON-NEGOTIABLE): TDD mandatory: Tests written → User approved → Tests fail → Then implement; Red-Green-Refactor cycle strictly enforced. All functionality must be specified with tests before implementation. Every feature must have corresponding test coverage before deployment.

### IV. Security-First Architecture
Security-First Architecture: Authentication and authorization implemented at every layer; User isolation is mandatory; JWT validation required for all protected endpoints. All endpoints must validate JWT tokens and enforce user_id matching. Proper error handling with standardized HTTP status codes is required.

### V. Separation of Concerns
Separation of Concerns: Frontend and backend clearly separated; Database operations isolated; API contracts well-defined. Maintain clear boundaries between frontend, backend, and database layers. Each layer should have well-defined responsibilities and clear interfaces.

### VI. User Privacy and Data Isolation
User Privacy and Data Isolation: Users can only access their own data; Strict enforcement of user_id matching; Zero tolerance for cross-user data access. Every database query must filter by user_id to ensure data isolation. No user may access another user's tasks or personal information.

## Technology Constraints
All development must comply with fixed technology stack requirements:
- Frontend: Next.js 16+, App Router, TypeScript, Tailwind CSS
- Backend: Python FastAPI, SQLModel ORM, Neon Serverless PostgreSQL
- Authentication: Better Auth (Frontend) + JWT-based authentication
- Architecture: Monorepo structure with decoupled frontend and backend
- Communication: REST API only (no direct DB access from frontend)

## Authentication & Security Standards
Authentication and Security Standards must be implemented consistently across the entire application:
- All API endpoints REQUIRE a valid JWT token
- JWT must be passed via: Authorization: Bearer <token>
- Backend MUST verify JWT signature using shared secret
- User identity MUST be extracted from token, NOT request body
- user_id in URL MUST match JWT user_id
- Any mismatch → 403 Forbidden
- Missing or invalid token → 401 Unauthorized
- Task ownership MUST be enforced on Read, Create, Update, Delete, and Complete toggle operations

## API Contract Enforcement
API Contract Enforcement: All endpoints must follow the exact contract specified. The following REST endpoints must be implemented EXACTLY:
- GET    /api/{user_id}/tasks → list all tasks of this user
- POST   /api/{user_id}/tasks → create new task
- GET    /api/{user_id}/tasks/{id} → get one task
- PUT    /api/{user_id}/tasks/{id} → update task
- DELETE /api/{user_id}/tasks/{id} → delete task
- PATCH  /api/{user_id}/tasks/{id}/complete → toggle complete/incomplete

Responses MUST be JSON, filtered strictly by authenticated user, and never expose other users' data.

## Database Design Standards
Database Design Standards: Use SQLModel ONLY; Connection via DATABASE_URL environment variable; Tasks table MUST include: id, user_id, title, description, completed, created_at, updated_at; Database schema MUST match @specs/database/schema.md exactly. No schema drift allowed. Proper indexes must be included for: tasks.user_id, tasks.completed, tasks.user_id + completed (composite).

## Frontend Rules
Frontend Rules: Server Components by default; Client Components only for interactivity; All API calls MUST go through a centralized API client; JWT token MUST be automatically attached to every request; UI must be responsive and mobile-friendly; No inline styles allowed. All UI must follow consistent design patterns with Tailwind CSS.

## Governance
All development must comply with this constitution. Specifications must follow the exact template structure. Any deviations require explicit approval from project stakeholders. The constitution supersedes all other practices. Amendments require documentation, approval, and migration plan if applicable.

**Version**: 2.0.0 | **Ratified**: 2026-02-08 | **Last Amended**: 2026-02-08
