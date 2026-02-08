# Feature Specification: Todo Backend API

**Feature Branch**: `002-todo-backend-api`
**Created**: 2026-02-08
**Status**: Draft
**Input**: Backend API for Todo application with FastAPI, SQLModel, JWT authentication, and task CRUD endpoints

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Secure Task Data Access (Priority: P1)

As a frontend application, I need to retrieve a user's tasks through an authenticated API so that only the task owner can view their personal tasks.

**Why this priority**: Core functionality - without secure task retrieval, the application cannot display user data. This is the foundation for all other operations.

**Independent Test**: Can be fully tested by sending an authenticated GET request to `/api/{user_id}/tasks` with a valid JWT token and verifying that only the authenticated user's tasks are returned. Returns 401 for missing/invalid tokens and 403 for mismatched user IDs.

**Acceptance Scenarios**:

1. **Given** a valid JWT token for user "user123", **When** GET request is sent to `/api/user123/tasks`, **Then** API returns 200 with array of tasks belonging to user123
2. **Given** a valid JWT token for user "user123", **When** GET request is sent to `/api/user456/tasks`, **Then** API returns 403 Forbidden
3. **Given** no JWT token, **When** GET request is sent to `/api/user123/tasks`, **Then** API returns 401 Unauthorized
4. **Given** an expired JWT token, **When** GET request is sent to `/api/user123/tasks`, **Then** API returns 401 Unauthorized
5. **Given** a valid JWT token, **When** GET request includes query parameter `status=completed`, **Then** API returns only completed tasks

---

### User Story 2 - Task Creation (Priority: P1)

As a frontend application, I need to create new tasks for authenticated users through the API so that users can add items to their todo list.

**Why this priority**: Essential for basic functionality - users must be able to create tasks. Without this, the application is read-only.

**Independent Test**: Can be fully tested by sending an authenticated POST request to `/api/{user_id}/tasks` with task data (title required, description optional) and verifying the task is created with correct user_id, returns 201 with created task data, and enforces validation rules.

**Acceptance Scenarios**:

1. **Given** a valid JWT token for user "user123", **When** POST request is sent to `/api/user123/tasks` with `{"title": "Buy groceries"}`, **Then** API returns 201 with created task including id, user_id, title, completed=false, and timestamps
2. **Given** a valid JWT token, **When** POST request is sent with `{"title": "Task", "description": "Details"}`, **Then** API returns 201 with task including both title and description
3. **Given** a valid JWT token, **When** POST request is sent with empty title, **Then** API returns 422 with validation error
4. **Given** a valid JWT token, **When** POST request is sent with title exceeding 200 characters, **Then** API returns 422 with validation error
5. **Given** no JWT token, **When** POST request is sent, **Then** API returns 401 Unauthorized

---

### User Story 3 - Task Completion Toggle (Priority: P2)

As a frontend application, I need to toggle task completion status through the API so that users can mark tasks as done or undone.

**Why this priority**: Core user interaction - marking tasks complete is a primary use case. Slightly lower priority than creation/viewing as it requires existing tasks.

**Independent Test**: Can be fully tested by sending an authenticated PATCH request to `/api/{user_id}/tasks/{id}/complete` and verifying the task's completed status is toggled, returns 200 with updated task, and enforces ownership validation.

**Acceptance Scenarios**:

1. **Given** a valid JWT token for user "user123" and an incomplete task with id=5, **When** PATCH request is sent to `/api/user123/tasks/5/complete`, **Then** API returns 200 with task where completed=true
2. **Given** a valid JWT token and a completed task, **When** PATCH request is sent to complete endpoint, **Then** API returns 200 with task where completed=false (toggled back)
3. **Given** a valid JWT token for user "user123", **When** PATCH request is sent to `/api/user123/tasks/999/complete` for non-existent task, **Then** API returns 404 Not Found
4. **Given** a valid JWT token for user "user123", **When** PATCH request is sent to complete a task owned by user456, **Then** API returns 404 Not Found (user isolation)

---

### User Story 4 - Task Update (Priority: P2)

As a frontend application, I need to update task details through the API so that users can modify task titles and descriptions.

**Why this priority**: Important for usability - users need to correct or enhance task information. Lower priority than creation/completion as it's less frequently used.

**Independent Test**: Can be fully tested by sending an authenticated PUT request to `/api/{user_id}/tasks/{id}` with updated task data and verifying changes are persisted, returns 200 with updated task, and enforces validation and ownership rules.

**Acceptance Scenarios**:

1. **Given** a valid JWT token for user "user123" and existing task with id=5, **When** PUT request is sent to `/api/user123/tasks/5` with `{"title": "Updated title", "description": "New description"}`, **Then** API returns 200 with updated task
2. **Given** a valid JWT token, **When** PUT request is sent with invalid data (empty title), **Then** API returns 422 with validation error
3. **Given** a valid JWT token for user "user123", **When** PUT request is sent to update a task owned by user456, **Then** API returns 404 Not Found

---

### User Story 5 - Task Deletion (Priority: P3)

As a frontend application, I need to delete tasks through the API so that users can remove unwanted items from their list.

**Why this priority**: Useful but not critical - users can work around missing deletion by marking tasks complete. Lower priority than other operations.

**Independent Test**: Can be fully tested by sending an authenticated DELETE request to `/api/{user_id}/tasks/{id}` and verifying the task is removed from database, returns 204 No Content, and enforces ownership validation.

**Acceptance Scenarios**:

1. **Given** a valid JWT token for user "user123" and existing task with id=5, **When** DELETE request is sent to `/api/user123/tasks/5`, **Then** API returns 204 No Content and task is removed
2. **Given** a valid JWT token for user "user123", **When** DELETE request is sent to `/api/user123/tasks/999` for non-existent task, **Then** API returns 404 Not Found
3. **Given** a valid JWT token for user "user123", **When** DELETE request is sent to delete a task owned by user456, **Then** API returns 404 Not Found

---

### User Story 6 - Single Task Retrieval (Priority: P3)

As a frontend application, I need to retrieve a specific task by ID through the API so that users can view detailed task information.

**Why this priority**: Nice to have - primarily used for edit forms. Lower priority as task list provides most needed information.

**Independent Test**: Can be fully tested by sending an authenticated GET request to `/api/{user_id}/tasks/{id}` and verifying the correct task is returned with all details, returns 200, and enforces ownership validation.

**Acceptance Scenarios**:

1. **Given** a valid JWT token for user "user123" and existing task with id=5, **When** GET request is sent to `/api/user123/tasks/5`, **Then** API returns 200 with complete task details
2. **Given** a valid JWT token for user "user123", **When** GET request is sent to `/api/user123/tasks/999` for non-existent task, **Then** API returns 404 Not Found
3. **Given** a valid JWT token for user "user123", **When** GET request is sent to retrieve a task owned by user456, **Then** API returns 404 Not Found

---

### Edge Cases

- What happens when JWT token expires during a request? System returns 401 with clear error message
- How does system handle concurrent updates to the same task? Last write wins (database handles with updated_at timestamp)
- What happens when user_id in path doesn't match user_id in JWT token? System returns 403 Forbidden
- How does system handle malformed JWT tokens? System returns 401 with "Not authenticated" message
- What happens when database connection fails? System returns 500 with generic error (details logged server-side)
- How does system handle SQL injection attempts in task data? SQLModel parameterized queries prevent injection
- What happens when task title contains special characters or emojis? System accepts and stores UTF-8 encoded text
- How does system handle very long description fields? Validation enforces reasonable limits (1000 characters assumed)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide REST API endpoint GET `/api/{user_id}/tasks` to list all tasks for authenticated user
- **FR-002**: System MUST provide REST API endpoint POST `/api/{user_id}/tasks` to create new tasks for authenticated user
- **FR-003**: System MUST provide REST API endpoint GET `/api/{user_id}/tasks/{id}` to retrieve single task for authenticated user
- **FR-004**: System MUST provide REST API endpoint PUT `/api/{user_id}/tasks/{id}` to update existing task for authenticated user
- **FR-005**: System MUST provide REST API endpoint DELETE `/api/{user_id}/tasks/{id}` to delete task for authenticated user
- **FR-006**: System MUST provide REST API endpoint PATCH `/api/{user_id}/tasks/{id}/complete` to toggle task completion status
- **FR-007**: System MUST verify JWT token signature using BETTER_AUTH_SECRET for all endpoints
- **FR-008**: System MUST extract user_id from JWT token payload ("sub" claim)
- **FR-009**: System MUST validate that user_id in URL path matches user_id extracted from JWT token
- **FR-010**: System MUST return 401 Unauthorized for missing, invalid, or expired JWT tokens
- **FR-011**: System MUST return 403 Forbidden when path user_id doesn't match token user_id
- **FR-012**: System MUST filter all database queries by authenticated user's user_id
- **FR-013**: System MUST validate task title is required and between 1-200 characters
- **FR-014**: System MUST allow optional task description up to 1000 characters
- **FR-015**: System MUST set completed field to false by default for new tasks
- **FR-016**: System MUST automatically set created_at timestamp when creating tasks
- **FR-017**: System MUST automatically update updated_at timestamp when modifying tasks
- **FR-018**: System MUST return 404 Not Found when requested task doesn't exist for authenticated user
- **FR-019**: System MUST return 422 Unprocessable Entity for validation errors with detailed error messages
- **FR-020**: System MUST support optional status query parameter (all/pending/completed) on list endpoint
- **FR-021**: System MUST use async database operations for all queries
- **FR-022**: System MUST enable CORS for requests from BETTER_AUTH_URL origin
- **FR-023**: System MUST return JSON responses for all endpoints
- **FR-024**: System MUST use stateless authentication (no server-side session storage)
- **FR-025**: System MUST persist all task data to Neon PostgreSQL database

### Key Entities

- **Task**: Represents a todo item belonging to a user
  - Unique identifier (integer primary key)
  - Owner reference (user_id as string, indexed for query performance)
  - Title (required text, 1-200 characters)
  - Description (optional text, up to 1000 characters)
  - Completion status (boolean, defaults to false)
  - Creation timestamp (datetime, auto-set)
  - Last update timestamp (datetime, auto-updated)
  - Relationship: Each task belongs to exactly one user (enforced by user_id foreign key concept, though user table is managed externally by Better Auth)

- **User**: Managed by Better Auth (not defined in this API)
  - Referenced by user_id in Task entity
  - JWT token contains user_id in "sub" claim

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: API responds to authenticated task list requests in under 500ms for users with up to 1000 tasks
- **SC-002**: API successfully handles 100 concurrent authenticated requests without errors
- **SC-003**: API correctly enforces user isolation - 100% of requests only access data belonging to authenticated user
- **SC-004**: API returns appropriate HTTP status codes for all scenarios (200/201/204 for success, 401/403/404/422/500 for errors)
- **SC-005**: API validation catches 100% of invalid task data (empty titles, oversized fields) before database operations
- **SC-006**: API maintains 99.9% uptime during normal operations
- **SC-007**: API successfully verifies JWT tokens with 100% accuracy (no false positives/negatives)
- **SC-008**: API database queries use indexes effectively - no full table scans for user-filtered queries
- **SC-009**: API handles database connection failures gracefully - returns 500 errors without crashing
- **SC-010**: API supports at least 10,000 tasks per user without performance degradation

## Assumptions *(optional)*

- Better Auth is configured and issuing valid JWT tokens with "sub" claim containing user_id
- Frontend application will handle token refresh before expiration
- Database connection string (DATABASE_URL) is valid and accessible
- BETTER_AUTH_SECRET is securely stored and matches the secret used by Better Auth
- User table exists in database (managed by Better Auth) with user_id as primary key
- Network latency between API and database is under 50ms (Neon serverless assumption)
- Task description length limit of 1000 characters is sufficient for typical use cases
- UTF-8 encoding is acceptable for all text fields
- Concurrent updates to same task are rare enough that last-write-wins is acceptable
- API will be deployed behind HTTPS in production (not enforced by API itself)

## Out of Scope *(optional)*

- User registration and authentication (handled by Better Auth)
- Password management and reset flows
- Email notifications for task reminders
- Task sharing or collaboration features
- Task categories, tags, or labels
- Task due dates or scheduling
- Task priority levels
- File attachments to tasks
- Task search functionality
- Task sorting options beyond default (created_at)
- Rate limiting or API throttling
- API versioning (v1, v2, etc.)
- Webhook notifications for task changes
- Bulk operations (create/update/delete multiple tasks)
- Task archiving or soft deletes
- Audit logging of task changes
- Data export functionality
- GraphQL API (REST only)

## Dependencies *(optional)*

- **Better Auth**: External authentication service that issues JWT tokens
- **Neon PostgreSQL**: Serverless database for task data persistence
- **FastAPI**: Python web framework for API implementation
- **SQLModel**: ORM for database models and queries
- **PyJWT or python-jose**: Library for JWT token verification
- **Pydantic**: Library for request/response validation
- **Frontend Application**: Consumer of this API (running at BETTER_AUTH_URL)

## Security Considerations *(optional)*

- All endpoints require valid JWT token in Authorization header (Bearer scheme)
- JWT signature verification prevents token tampering
- User isolation enforced at database query level (WHERE user_id = ...)
- Path parameter user_id must match token user_id (prevents privilege escalation)
- SQL injection prevented by SQLModel parameterized queries
- CORS restricted to BETTER_AUTH_URL origin only
- Sensitive data (BETTER_AUTH_SECRET, DATABASE_URL) stored in environment variables
- No user passwords handled by this API (delegated to Better Auth)
- Error messages don't leak sensitive information (generic 500 errors)
- Database credentials not exposed in API responses or logs
