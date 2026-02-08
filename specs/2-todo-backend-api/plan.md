# Implementation Plan: Todo Backend API

**Branch**: `002-todo-backend-api` | **Date**: 2026-02-08 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/2-todo-backend-api/spec.md`

## Summary

This plan covers the implementation of a secure, production-ready FastAPI backend for the Todo application. The backend provides 6 REST API endpoints for task CRUD operations with JWT-based authentication, user isolation, and async database operations using Neon PostgreSQL. The implementation prioritizes security (JWT verification, user isolation), performance (async operations, proper indexing), and integration with the existing Next.js frontend.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI 0.109+, SQLModel 0.0.14+, PyJWT 2.8+, asyncpg 0.29+, python-dotenv 1.0+, uvicorn 0.27+
**Storage**: Neon Serverless PostgreSQL (async via asyncpg driver)
**Testing**: pytest with pytest-asyncio for async tests, httpx for API testing
**Target Platform**: Linux/Windows server (containerizable with Docker)
**Project Type**: Web backend API (monorepo structure with separate frontend)
**Performance Goals**: <500ms response time for list queries with 1000 tasks, support 100 concurrent requests
**Constraints**: <200ms p95 latency for single task operations, async-only database operations for Neon compatibility
**Scale/Scope**: Support 10,000+ tasks per user, 100+ concurrent users, stateless horizontal scaling

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Technology Stack Adherence ✅
- Using FastAPI (required)
- Using SQLModel (required)
- Using Neon PostgreSQL (required)
- Using JWT authentication (required)
- No alternative technologies introduced

### Security-First Architecture ✅
- JWT validation on all endpoints (Depends(get_current_user))
- User isolation enforced at query level (WHERE user_id = ...)
- Path user_id must match token user_id (403 on mismatch)
- Proper error codes (401, 403, 404, 422, 500)

### API Contract Enforcement ✅
- All 6 required endpoints implemented exactly as specified
- Exact paths: /api/{user_id}/tasks, /api/{user_id}/tasks/{id}, /api/{user_id}/tasks/{id}/complete
- JSON responses only
- User-filtered data only

### Database Design Standards ✅
- SQLModel only (no raw SQL)
- DATABASE_URL from environment
- Task model: id, user_id, title, description, completed, created_at, updated_at
- Indexes: user_id, completed, composite (user_id + completed)

### Separation of Concerns ✅
- Backend isolated from frontend
- Database operations in dedicated layer
- API contracts well-defined
- No direct database access from frontend

**Gate Status**: PASSED - All constitution requirements satisfied

## Project Structure

### Documentation (this feature)

```text
specs/2-todo-backend-api/
├── spec.md              # Feature specification (completed)
├── plan.md              # This file (current)
├── research.md          # Phase 0 output (if needed)
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (OpenAPI schema)
│   └── openapi.yaml
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
backend/
├── main.py              # FastAPI app entry point, CORS, startup/shutdown
├── config.py            # Environment variables, settings
├── database.py          # Async engine, session management, get_db dependency
├── models/
│   ├── __init__.py
│   ├── task.py          # Task SQLModel (table=True), TaskCreate, TaskUpdate, TaskRead
│   └── user.py          # User reference (not a table, just for type hints)
├── dependencies/
│   ├── __init__.py
│   └── auth.py          # get_current_user dependency (JWT verification)
├── routes/
│   ├── __init__.py
│   └── tasks.py         # All 6 task endpoints with user isolation
├── schemas/
│   ├── __init__.py
│   └── error.py         # Error response models
└── tests/
    ├── __init__.py
    ├── conftest.py      # Pytest fixtures (test DB, test client, mock JWT)
    ├── test_auth.py     # JWT verification tests
    ├── test_tasks.py    # Task CRUD endpoint tests
    └── test_models.py   # SQLModel validation tests

.env                     # Environment variables (DATABASE_URL, BETTER_AUTH_SECRET)
requirements.txt         # Python dependencies
```

**Structure Decision**: Web application structure with separate backend folder. Frontend already exists in `/frontend/`. Backend is completely isolated with its own dependencies, tests, and deployment configuration. This follows the monorepo pattern specified in the constitution.

## Complexity Tracking

> No constitution violations - this section is not needed.

## Phase 0: Research & Decision Documentation

**Status**: SKIPPED - All technical decisions are predetermined by constitution and specification.

**Rationale**: The specification and constitution provide complete technical context:
- Tech stack is fixed (FastAPI, SQLModel, Neon, JWT)
- API contract is fully specified (6 endpoints with exact paths)
- Authentication mechanism is defined (JWT with BETTER_AUTH_SECRET)
- Database schema is specified (Task model with required fields)
- No ambiguities or NEEDS CLARIFICATION markers in spec

**Output**: No research.md needed - proceeding directly to Phase 1.

## Phase 1: Project Setup & Environment

**Difficulty**: Easy
**Estimated Duration**: 1-2 hours
**Dependencies**: None

### Tasks

**1.1 Create backend folder structure**
- Create `backend/` directory at repository root
- Create subdirectories: `models/`, `dependencies/`, `routes/`, `schemas/`, `tests/`
- Create `__init__.py` files for Python package structure

**1.2 Install required Python packages**
- Create `requirements.txt` with:
  - fastapi[all]>=0.109.0
  - sqlmodel>=0.0.14
  - asyncpg>=0.29.0
  - pyjwt>=2.8.0
  - python-dotenv>=1.0.0
  - uvicorn[standard]>=0.27.0
  - pytest>=7.4.0
  - pytest-asyncio>=0.21.0
  - httpx>=0.26.0
- Install with `pip install -r requirements.txt`

**1.3 Create configuration module (config.py)**
- Load environment variables using python-dotenv
- Define Settings class with:
  - DATABASE_URL (required)
  - BETTER_AUTH_SECRET (required)
  - BETTER_AUTH_URL (for CORS origin)
  - ENVIRONMENT (dev/prod)
- Validate required variables on startup

**1.4 Create FastAPI application (main.py)**
- Initialize FastAPI app with title, version, description
- Configure CORS middleware:
  - Allow origin from BETTER_AUTH_URL (http://localhost:3000)
  - Allow credentials: True
  - Allow methods: ["GET", "POST", "PUT", "DELETE", "PATCH"]
  - Allow headers: ["Authorization", "Content-Type"]
- Add startup event for database connection test
- Add shutdown event for cleanup
- Include task router with prefix="/api"

**1.5 Create .env file template**
- Document required environment variables
- Add .env to .gitignore
- Create .env.example with placeholder values

**Acceptance Criteria**:
- Backend folder structure exists with all required directories
- All dependencies install without errors
- FastAPI app starts with `uvicorn backend.main:app --reload`
- CORS headers present in OPTIONS requests
- Environment variables load correctly

## Phase 2: Database Connection & Session Management

**Difficulty**: Medium
**Estimated Duration**: 2-3 hours
**Dependencies**: Phase 1 complete

### Tasks

**2.1 Create async database engine (database.py)**
- Import create_async_engine from sqlalchemy.ext.asyncio
- Create async engine with DATABASE_URL
- Configure engine parameters:
  - echo=False (set True for debugging)
  - pool_pre_ping=True (connection health check)
  - pool_size=5, max_overflow=10 (Neon connection limits)
- Handle SSL requirements (?sslmode=require in URL)

**2.2 Implement async session factory**
- Create async_session_maker using sessionmaker
- Configure: class_=AsyncSession, expire_on_commit=False
- Implement get_db dependency:
  - Yield async session
  - Ensure session.close() in finally block
  - Handle connection errors gracefully

**2.3 Create database initialization script**
- Implement create_db_and_tables() function
- Use SQLModel.metadata.create_all() with async engine
- Add CLI command or startup event for initial setup
- Document: "Run once for dev, use migrations for prod"

**2.4 Test database connectivity**
- Create test endpoint GET /health
- Execute simple query (SELECT 1)
- Return database status in response
- Handle connection failures with 503 status

**Acceptance Criteria**:
- Async engine connects to Neon PostgreSQL successfully
- get_db dependency yields working async session
- Database tables can be created with create_db_and_tables()
- Health endpoint returns 200 with database status
- Connection errors are caught and logged

## Phase 3: JWT Authentication & User Dependency

**Difficulty**: Hard (security critical)
**Estimated Duration**: 3-4 hours
**Dependencies**: Phase 1 complete

### Tasks

**3.1 Create JWT verification dependency (dependencies/auth.py)**
- Import jwt from PyJWT
- Implement get_current_user(authorization: str = Header(None)):
  - Extract token from "Bearer <token>" format
  - Return 401 if Authorization header missing
  - Decode JWT with BETTER_AUTH_SECRET
  - Verify signature (algorithm="HS256")
  - Extract user_id from "sub" claim
  - Return 401 if token expired (ExpiredSignatureError)
  - Return 401 if token invalid (JWTError)
  - Return user_id as string

**3.2 Create user validation helper**
- Implement validate_user_access(path_user_id: str, token_user_id: str):
  - Compare path_user_id == token_user_id
  - Raise HTTPException(403) if mismatch
  - Return True if match
- Use in all route handlers

**3.3 Add authentication error responses**
- Define error schemas in schemas/error.py:
  - ErrorResponse(detail: str)
- Document error responses in OpenAPI:
  - 401: {"detail": "Not authenticated"}
  - 403: {"detail": "Forbidden"}

**3.4 Test JWT verification**
- Create test fixtures with valid/invalid/expired tokens
- Test missing Authorization header → 401
- Test invalid token format → 401
- Test expired token → 401
- Test valid token → extracts correct user_id
- Test user_id mismatch → 403

**Acceptance Criteria**:
- get_current_user dependency successfully decodes valid JWT
- Missing/invalid/expired tokens return 401
- User ID extraction works correctly
- Path user_id vs token user_id validation enforced
- All authentication tests pass

## Phase 4: Database Models & Schemas

**Difficulty**: Medium
**Estimated Duration**: 2-3 hours
**Dependencies**: Phase 2 complete

### Tasks

**4.1 Define Task SQLModel (models/task.py)**
- Create Task class with table=True:
  - id: Optional[int] = Field(default=None, primary_key=True)
  - user_id: str = Field(index=True, nullable=False)
  - title: str = Field(min_length=1, max_length=200, nullable=False)
  - description: Optional[str] = Field(default=None, max_length=1000)
  - completed: bool = Field(default=False, index=True)
  - created_at: datetime = Field(default_factory=datetime.utcnow)
  - updated_at: datetime = Field(default_factory=datetime.utcnow)
- Add composite index: Index("idx_user_completed", "user_id", "completed")

**4.2 Create Pydantic request/response models**
- TaskCreate(SQLModel):
  - title: str (1-200 chars)
  - description: Optional[str] (max 1000 chars)
- TaskUpdate(SQLModel):
  - title: Optional[str] (1-200 chars)
  - description: Optional[str] (max 1000 chars)
  - completed: Optional[bool]
- TaskRead(SQLModel):
  - All Task fields for response
  - Inherits from Task but not table=True

**4.3 Add model validation**
- Implement @validator for title (strip whitespace, check length)
- Implement @validator for description (strip whitespace if present)
- Add custom error messages for validation failures

**4.4 Create database migration strategy**
- Document: "Use Alembic for production migrations"
- For development: use create_db_and_tables()
- Add migration notes to quickstart.md

**Acceptance Criteria**:
- Task model creates table with correct schema
- All fields have proper types and constraints
- Indexes are created (user_id, completed, composite)
- Pydantic models validate input correctly
- Invalid data raises 422 with clear error messages

## Phase 5: API Routes & CRUD Logic

**Difficulty**: Medium-Hard
**Estimated Duration**: 4-5 hours
**Dependencies**: Phase 3 and Phase 4 complete

### Tasks

**5.1 Create task router (routes/tasks.py)**
- Initialize APIRouter with prefix="" (prefix added in main.py)
- Import dependencies: get_current_user, get_db
- Import models: Task, TaskCreate, TaskUpdate, TaskRead

**5.2 Implement GET /api/{user_id}/tasks (list tasks)**
- Route: @router.get("/{user_id}/tasks", response_model=List[TaskRead])
- Dependencies: current_user = Depends(get_current_user), db = Depends(get_db)
- Validate: validate_user_access(user_id, current_user)
- Query: SELECT * FROM tasks WHERE user_id = current_user
- Optional: filter by status query param (?status=completed)
- Return: List of TaskRead objects
- Handle: Empty list if no tasks

**5.3 Implement POST /api/{user_id}/tasks (create task)**
- Route: @router.post("/{user_id}/tasks", response_model=TaskRead, status_code=201)
- Dependencies: current_user, db
- Validate: validate_user_access(user_id, current_user)
- Create: Task object with user_id=current_user, **task_create.dict()
- Save: db.add(task), await db.commit(), await db.refresh(task)
- Return: TaskRead with id and timestamps
- Handle: Validation errors → 422

**5.4 Implement GET /api/{user_id}/tasks/{id} (get single task)**
- Route: @router.get("/{user_id}/tasks/{id}", response_model=TaskRead)
- Dependencies: current_user, db
- Validate: validate_user_access(user_id, current_user)
- Query: SELECT * FROM tasks WHERE id = id AND user_id = current_user
- Return: TaskRead if found
- Handle: Not found → 404

**5.5 Implement PUT /api/{user_id}/tasks/{id} (update task)**
- Route: @router.put("/{user_id}/tasks/{id}", response_model=TaskRead)
- Dependencies: current_user, db
- Validate: validate_user_access(user_id, current_user)
- Query: Find task by id AND user_id
- Update: Set updated fields, updated_at = datetime.utcnow()
- Save: await db.commit(), await db.refresh(task)
- Return: TaskRead with updated data
- Handle: Not found → 404, validation errors → 422

**5.6 Implement DELETE /api/{user_id}/tasks/{id} (delete task)**
- Route: @router.delete("/{user_id}/tasks/{id}", status_code=204)
- Dependencies: current_user, db
- Validate: validate_user_access(user_id, current_user)
- Query: Find task by id AND user_id
- Delete: await db.delete(task), await db.commit()
- Return: 204 No Content
- Handle: Not found → 404

**5.7 Implement PATCH /api/{user_id}/tasks/{id}/complete (toggle completion)**
- Route: @router.patch("/{user_id}/tasks/{id}/complete", response_model=TaskRead)
- Dependencies: current_user, db
- Validate: validate_user_access(user_id, current_user)
- Query: Find task by id AND user_id
- Toggle: task.completed = not task.completed, updated_at = datetime.utcnow()
- Save: await db.commit(), await db.refresh(task)
- Return: TaskRead with toggled completed status
- Handle: Not found → 404

**Acceptance Criteria**:
- All 6 endpoints implemented with correct paths
- User isolation enforced on every query
- Path user_id vs token user_id validated
- Proper status codes (200, 201, 204, 401, 403, 404, 422)
- Async database operations used throughout
- All endpoints return JSON responses

## Phase 6: Error Handling, Testing & Polish

**Difficulty**: Medium
**Estimated Duration**: 3-4 hours
**Dependencies**: Phase 5 complete

### Tasks

**6.1 Standardize error responses**
- Create custom exception handlers in main.py
- Handle HTTPException with consistent format
- Handle RequestValidationError (422) with detailed messages
- Handle database errors (500) with generic message
- Log all errors with request context

**6.2 Add request/response logging**
- Implement middleware for request logging
- Log: method, path, user_id, status_code, duration
- Use structured logging (JSON format)
- Configure log levels (INFO for requests, ERROR for failures)

**6.3 Write comprehensive tests (tests/)**
- test_auth.py:
  - Test JWT verification with valid/invalid/expired tokens
  - Test user_id validation (match/mismatch)
- test_tasks.py:
  - Test all 6 endpoints with valid auth
  - Test user isolation (can't access other user's tasks)
  - Test validation errors (empty title, long fields)
  - Test not found scenarios
  - Test status query parameter
- test_models.py:
  - Test Task model validation
  - Test Pydantic schema validation

**6.4 Create API documentation**
- Configure OpenAPI schema in main.py
- Add endpoint descriptions and examples
- Document authentication requirements
- Export OpenAPI schema to contracts/openapi.yaml
- Add example requests/responses

**6.5 Performance optimization**
- Add database query optimization (select specific fields)
- Implement connection pooling tuning
- Add response caching headers where appropriate
- Profile slow queries and add indexes if needed

**6.6 Create quickstart documentation**
- Write quickstart.md with:
  - Prerequisites (Python 3.11+, Neon database)
  - Installation steps
  - Environment setup
  - Running the server
  - Testing endpoints with curl/httpx
  - Common troubleshooting

**Acceptance Criteria**:
- All error responses follow consistent format
- Request/response logging works correctly
- Test coverage >80% for critical paths
- All tests pass (pytest)
- OpenAPI documentation is complete and accurate
- Quickstart guide enables new developers to run backend

## Major Risks & Mitigations

### 1. JWT Secret Mismatch Between Frontend & Backend
**Risk**: If BETTER_AUTH_SECRET differs between frontend (Better Auth) and backend, all requests will fail with 401.
**Impact**: Complete authentication failure, app unusable
**Mitigation**:
- Use exact same BETTER_AUTH_SECRET value in both .env files
- Add startup validation to verify secret is set
- Document secret sharing in quickstart.md
- Test with real frontend JWT tokens early

### 2. User ID Path vs Token Mismatch Exploitation
**Risk**: Malicious user could try to access other users' data by changing path user_id while keeping their own token.
**Impact**: Data breach, unauthorized access
**Mitigation**:
- Strict == comparison between path_user_id and token_user_id
- Return 403 Forbidden on mismatch (not 404 to avoid info leak)
- Log all 403 errors for security monitoring
- Add integration tests for this scenario

### 3. Neon Connection Pooling / SSL Issues
**Risk**: Neon serverless PostgreSQL has specific connection requirements (SSL, pooling limits).
**Impact**: Connection failures, performance degradation
**Mitigation**:
- Use ?sslmode=require in DATABASE_URL
- Configure appropriate pool_size (5) and max_overflow (10)
- Use asyncpg driver (recommended by Neon)
- Implement connection health checks
- Add retry logic for transient failures

### 4. CORS Blocking Frontend Requests
**Risk**: Incorrect CORS configuration prevents frontend from calling backend API.
**Impact**: Frontend cannot communicate with backend
**Mitigation**:
- Configure CORS to allow BETTER_AUTH_URL origin
- Allow credentials (for cookies if needed later)
- Allow all required methods (GET, POST, PUT, DELETE, PATCH)
- Allow Authorization and Content-Type headers
- Test CORS with actual frontend early

### 5. Async/Await Misuse Causing Blocking Operations
**Risk**: Forgetting await on database operations causes blocking, degrading performance.
**Impact**: Poor performance, connection pool exhaustion
**Mitigation**:
- Use async def for all route handlers
- Always await database operations
- Use AsyncSession consistently
- Add linting rules to catch missing await
- Performance test with concurrent requests

### 6. Database Migration Conflicts
**Risk**: Schema changes in development conflict with production database state.
**Impact**: Deployment failures, data loss
**Mitigation**:
- Use Alembic for production migrations (document in Phase 4)
- Never use create_all() in production
- Test migrations on staging environment
- Keep migration scripts in version control
- Document rollback procedures

## Summary

**Total Phases**: 6 (Phase 0 skipped - no research needed)
**Estimated Total Duration**: 15-20 hours
**Highest Risk Phase**: Phase 3 (JWT Authentication) - security critical, complex error handling
**First Working Milestone**: Phase 3 complete - successful JWT verification + empty /tasks list returns 200
**Integration Success Indicator**: Frontend can list/create/update/delete tasks after login with real JWT tokens
**Next Deliverable**:
1. After this plan: Create data-model.md (Phase 1 output)
2. After data-model.md: Create contracts/openapi.yaml (Phase 1 output)
3. After contracts: Create quickstart.md (Phase 1 output)
4. After Phase 1 complete: Run `/sp.tasks` to generate tasks.md with detailed implementation tasks

**Critical Path**:
Phase 1 (Setup) → Phase 2 (Database) → Phase 3 (Auth) → Phase 4 (Models) → Phase 5 (Routes) → Phase 6 (Polish)

**Parallel Work Opportunities**:
- Phase 4 (Models) can start once Phase 2 (Database) is complete
- Phase 6 (Tests) can be written alongside Phase 5 (Routes) using TDD approach
- Documentation (quickstart.md) can be written anytime after Phase 1

**Key Success Metrics**:
- All 6 API endpoints functional and tested
- 100% user isolation enforcement (no cross-user data access)
- <500ms response time for list queries with 1000 tasks
- >80% test coverage for critical paths
- Zero authentication bypasses in security testing
- Frontend successfully integrates with all endpoints
