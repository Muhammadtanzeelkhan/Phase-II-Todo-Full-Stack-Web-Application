# Tasks: Todo Backend API

**Input**: Design documents from `/specs/2-todo-backend-api/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), data-model.md, contracts/openapi.yaml, quickstart.md

**Tests**: Tests are NOT included in this task list as they were not explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app structure**: `backend/` at repository root
- All backend code in `backend/` directory
- Frontend already exists in `frontend/` directory

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create backend folder structure (backend/, backend/models/, backend/dependencies/, backend/routes/, backend/schemas/, backend/tests/)
- [ ] T002 Create requirements.txt with dependencies (fastapi[all]>=0.109.0, sqlmodel>=0.0.14, asyncpg>=0.29.0, pyjwt>=2.8.0, python-dotenv>=1.0.0, uvicorn[standard]>=0.27.0, pytest>=7.4.0, pytest-asyncio>=0.21.0, httpx>=0.26.0)
- [ ] T003 [P] Create .env.example file in backend/ with environment variable template
- [ ] T004 [P] Create .gitignore for backend/ (add .env, __pycache__, .pytest_cache, *.pyc)
- [ ] T005 [P] Create __init__.py files in backend/models/, backend/dependencies/, backend/routes/, backend/schemas/, backend/tests/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Configuration & Environment

- [ ] T006 Create config.py in backend/ with Settings class (load DATABASE_URL, BETTER_AUTH_SECRET, BETTER_AUTH_URL, ENVIRONMENT from .env using python-dotenv)
- [ ] T007 Create .env file in backend/ with actual environment variables (DATABASE_URL, BETTER_AUTH_SECRET, BETTER_AUTH_URL)

### Database Connection & Session

- [ ] T008 Create database.py in backend/ with async engine setup (create_async_engine with DATABASE_URL, pool_size=5, max_overflow=10, pool_pre_ping=True)
- [ ] T009 Implement async_session_maker in backend/database.py (sessionmaker with AsyncSession, expire_on_commit=False)
- [ ] T010 Implement get_db dependency in backend/database.py (yield async session with proper cleanup in finally block)
- [ ] T011 Create create_db_and_tables function in backend/database.py (SQLModel.metadata.create_all with async engine)

### JWT Authentication

- [ ] T012 Create auth.py in backend/dependencies/ with get_current_user dependency (extract Bearer token from Authorization header, decode JWT with BETTER_AUTH_SECRET, extract user_id from "sub" claim, handle ExpiredSignatureError → 401, handle JWTError → 401, return user_id as string)
- [ ] T013 Create validate_user_access helper in backend/dependencies/auth.py (compare path_user_id == token_user_id, raise HTTPException(403) if mismatch)

### Database Models & Schemas

- [ ] T014 Create task.py in backend/models/ with Task SQLModel (table=True, fields: id Optional[int] primary_key, user_id str indexed, title str 1-200 chars, description Optional[str] max 1000 chars, completed bool default False indexed, created_at datetime, updated_at datetime)
- [ ] T015 Add composite index to Task model in backend/models/task.py (Index("idx_user_completed", "user_id", "completed"))
- [ ] T016 [P] Create TaskCreate Pydantic model in backend/models/task.py (title str 1-200 chars, description Optional[str] max 1000 chars)
- [ ] T017 [P] Create TaskUpdate Pydantic model in backend/models/task.py (title Optional[str] 1-200 chars, description Optional[str] max 1000 chars, completed Optional[bool])
- [ ] T018 [P] Create TaskRead Pydantic model in backend/models/task.py (all Task fields for response)

### Error Schemas

- [ ] T019 [P] Create error.py in backend/schemas/ with ErrorResponse model (detail: str)

### FastAPI Application Setup

- [ ] T020 Create main.py in backend/ with FastAPI app initialization (title="Todo Backend API", version="1.0.0", description from spec)
- [ ] T021 Configure CORS middleware in backend/main.py (allow_origins=[BETTER_AUTH_URL], allow_credentials=True, allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"], allow_headers=["Authorization", "Content-Type"])
- [ ] T022 Add startup event in backend/main.py for database connection test
- [ ] T023 Add shutdown event in backend/main.py for cleanup

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Secure Task Data Access (Priority: P1) 🎯 MVP

**Goal**: Implement authenticated endpoint to list user's tasks with optional status filtering

**Independent Test**: Send authenticated GET request to `/api/{user_id}/tasks` with valid JWT token and verify only authenticated user's tasks are returned. Test 401 for missing/invalid tokens and 403 for mismatched user IDs.

### Implementation for User Story 1

- [ ] T024 [US1] Create tasks.py in backend/routes/ with APIRouter (prefix="")
- [ ] T025 [US1] Implement GET /api/{user_id}/tasks endpoint in backend/routes/tasks.py (route decorator, dependencies: get_current_user and get_db, validate_user_access, query tasks WHERE user_id=current_user, optional status query param filter, return List[TaskRead], handle empty list)
- [ ] T026 [US1] Include tasks router in backend/main.py (app.include_router with prefix="/api")
- [ ] T027 [US1] Test endpoint manually with curl or httpx (verify 200 with tasks, 401 without token, 403 with mismatched user_id, status filter works)

**Checkpoint**: At this point, User Story 1 should be fully functional - users can list their tasks securely

---

## Phase 4: User Story 2 - Task Creation (Priority: P1)

**Goal**: Implement authenticated endpoint to create new tasks with validation

**Independent Test**: Send authenticated POST request to `/api/{user_id}/tasks` with task data and verify task is created with correct user_id, returns 201, and enforces validation rules.

### Implementation for User Story 2

- [ ] T028 [US2] Implement POST /api/{user_id}/tasks endpoint in backend/routes/tasks.py (route decorator with status_code=201, dependencies: get_current_user and get_db, validate_user_access, create Task with user_id=current_user and request data, db.add, db.commit, db.refresh, return TaskRead, handle validation errors → 422)
- [ ] T029 [US2] Test endpoint manually (verify 201 with created task, 401 without token, 403 with mismatched user_id, 422 with empty title, 422 with title >200 chars)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - users can list and create tasks

---

## Phase 5: User Story 3 - Task Completion Toggle (Priority: P2)

**Goal**: Implement authenticated endpoint to toggle task completion status

**Independent Test**: Send authenticated PATCH request to `/api/{user_id}/tasks/{id}/complete` and verify task's completed status is toggled, returns 200, and enforces ownership validation.

### Implementation for User Story 3

- [ ] T030 [US3] Implement PATCH /api/{user_id}/tasks/{id}/complete endpoint in backend/routes/tasks.py (route decorator, dependencies: get_current_user and get_db, validate_user_access, query task by id AND user_id, toggle completed status, update updated_at, db.commit, db.refresh, return TaskRead, handle not found → 404)
- [ ] T031 [US3] Test endpoint manually (verify 200 with toggled status, 404 for non-existent task, 404 for other user's task, 401 without token, 403 with mismatched user_id)

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently - users can list, create, and toggle tasks

---

## Phase 6: User Story 4 - Task Update (Priority: P2)

**Goal**: Implement authenticated endpoint to update task details

**Independent Test**: Send authenticated PUT request to `/api/{user_id}/tasks/{id}` with updated data and verify changes are persisted, returns 200, and enforces validation and ownership rules.

### Implementation for User Story 4

- [ ] T032 [US4] Implement PUT /api/{user_id}/tasks/{id} endpoint in backend/routes/tasks.py (route decorator, dependencies: get_current_user and get_db, validate_user_access, query task by id AND user_id, update fields from TaskUpdate, update updated_at, db.commit, db.refresh, return TaskRead, handle not found → 404, handle validation errors → 422)
- [ ] T033 [US4] Test endpoint manually (verify 200 with updated task, 404 for non-existent task, 404 for other user's task, 422 with invalid data, 401 without token, 403 with mismatched user_id)

**Checkpoint**: At this point, User Stories 1-4 should all work independently - users can list, create, toggle, and update tasks

---

## Phase 7: User Story 5 - Task Deletion (Priority: P3)

**Goal**: Implement authenticated endpoint to delete tasks

**Independent Test**: Send authenticated DELETE request to `/api/{user_id}/tasks/{id}` and verify task is removed, returns 204, and enforces ownership validation.

### Implementation for User Story 5

- [ ] T034 [US5] Implement DELETE /api/{user_id}/tasks/{id} endpoint in backend/routes/tasks.py (route decorator with status_code=204, dependencies: get_current_user and get_db, validate_user_access, query task by id AND user_id, db.delete, db.commit, return None, handle not found → 404)
- [ ] T035 [US5] Test endpoint manually (verify 204 with task removed, 404 for non-existent task, 404 for other user's task, 401 without token, 403 with mismatched user_id)

**Checkpoint**: At this point, User Stories 1-5 should all work independently - users can list, create, toggle, update, and delete tasks

---

## Phase 8: User Story 6 - Single Task Retrieval (Priority: P3)

**Goal**: Implement authenticated endpoint to retrieve a specific task by ID

**Independent Test**: Send authenticated GET request to `/api/{user_id}/tasks/{id}` and verify correct task is returned with all details, returns 200, and enforces ownership validation.

### Implementation for User Story 6

- [ ] T036 [US6] Implement GET /api/{user_id}/tasks/{id} endpoint in backend/routes/tasks.py (route decorator, dependencies: get_current_user and get_db, validate_user_access, query task by id AND user_id, return TaskRead, handle not found → 404)
- [ ] T037 [US6] Test endpoint manually (verify 200 with task details, 404 for non-existent task, 404 for other user's task, 401 without token, 403 with mismatched user_id)

**Checkpoint**: All user stories should now be independently functional - complete CRUD operations available

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

### Error Handling & Logging

- [ ] T038 [P] Add custom exception handlers in backend/main.py (HTTPException handler with consistent format, RequestValidationError handler for 422, database error handler for 500)
- [ ] T039 [P] Implement request logging middleware in backend/main.py (log method, path, user_id, status_code, duration)
- [ ] T040 [P] Configure structured logging in backend/main.py (JSON format, INFO for requests, ERROR for failures)

### Documentation & Validation

- [ ] T041 [P] Configure OpenAPI schema in backend/main.py (add endpoint descriptions, add authentication requirements, add example requests/responses)
- [ ] T042 [P] Export OpenAPI schema to specs/2-todo-backend-api/contracts/openapi.yaml (verify matches existing contract)
- [ ] T043 Run quickstart.md validation (follow all steps in quickstart.md, verify server starts, verify all endpoints work, verify CORS works with frontend)

### Performance & Security

- [ ] T044 [P] Add database query optimization in backend/routes/tasks.py (select specific fields where possible, verify indexes are used)
- [ ] T045 [P] Add response caching headers where appropriate in backend/routes/tasks.py
- [ ] T046 [P] Review and harden security (verify JWT verification, verify user isolation, verify input validation, verify error messages don't leak info)

### Integration Testing

- [ ] T047 Test end-to-end integration with frontend (start backend on localhost:8000, start frontend on localhost:3000, login on frontend, verify JWT token is sent, verify all CRUD operations work, verify CORS works, verify error handling works)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-8)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 9)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 3 (P2)**: Can start after Foundational (Phase 2) - No dependencies on other stories (operates on existing tasks)
- **User Story 4 (P2)**: Can start after Foundational (Phase 2) - No dependencies on other stories (operates on existing tasks)
- **User Story 5 (P3)**: Can start after Foundational (Phase 2) - No dependencies on other stories (operates on existing tasks)
- **User Story 6 (P3)**: Can start after Foundational (Phase 2) - No dependencies on other stories (operates on existing tasks)

### Within Each User Story

- Core implementation before manual testing
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T003, T004, T005)
- All Foundational tasks marked [P] can run in parallel within their subsections:
  - T016, T017, T018 (Pydantic models)
  - T019 (error schema)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All Polish tasks marked [P] can run in parallel (T038, T039, T040, T041, T042, T044, T045, T046)
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: Foundational Phase

```bash
# After T015 completes, launch Pydantic models together:
Task: "Create TaskCreate Pydantic model in backend/models/task.py"
Task: "Create TaskUpdate Pydantic model in backend/models/task.py"
Task: "Create TaskRead Pydantic model in backend/models/task.py"
Task: "Create error.py in backend/schemas/ with ErrorResponse model"
```

## Parallel Example: User Stories (with team)

```bash
# After Foundational phase completes, launch user stories in parallel:
Developer A: Phase 3 (User Story 1 - List tasks)
Developer B: Phase 4 (User Story 2 - Create tasks)
Developer C: Phase 5 (User Story 3 - Toggle completion)
```

---

## Implementation Strategy

### MVP First (User Stories 1 & 2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (List tasks)
4. Complete Phase 4: User Story 2 (Create tasks)
5. **STOP and VALIDATE**: Test User Stories 1 & 2 independently
6. Deploy/demo if ready - users can now view and create tasks

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (can list tasks)
3. Add User Story 2 → Test independently → Deploy/Demo (MVP! can list and create)
4. Add User Story 3 → Test independently → Deploy/Demo (can toggle completion)
5. Add User Story 4 → Test independently → Deploy/Demo (can update tasks)
6. Add User Story 5 → Test independently → Deploy/Demo (can delete tasks)
7. Add User Story 6 → Test independently → Deploy/Demo (can view single task)
8. Add Polish → Final production-ready version
9. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (List)
   - Developer B: User Story 2 (Create)
   - Developer C: User Story 3 (Toggle)
   - Developer D: User Story 4 (Update)
   - Developer E: User Story 5 (Delete)
   - Developer F: User Story 6 (Get single)
3. Stories complete and integrate independently
4. Team completes Polish together

---

## Summary

**Total Tasks**: 47 tasks
**Task Breakdown by Phase**:
- Phase 1 (Setup): 5 tasks
- Phase 2 (Foundational): 18 tasks (BLOCKING)
- Phase 3 (US1 - List): 4 tasks
- Phase 4 (US2 - Create): 2 tasks
- Phase 5 (US3 - Toggle): 2 tasks
- Phase 6 (US4 - Update): 2 tasks
- Phase 7 (US5 - Delete): 2 tasks
- Phase 8 (US6 - Get): 2 tasks
- Phase 9 (Polish): 10 tasks

**Parallel Opportunities**: 13 tasks marked [P] can run in parallel within their phases

**Independent Test Criteria**:
- US1: Can list tasks with authentication and filtering
- US2: Can create tasks with validation
- US3: Can toggle task completion
- US4: Can update task details
- US5: Can delete tasks
- US6: Can retrieve single task

**Suggested MVP Scope**: User Stories 1 & 2 (List + Create) = 6 implementation tasks after foundation

**Critical Path**: Setup (5) → Foundational (18) → US1 (4) → US2 (2) → Polish (10) = 39 tasks for MVP

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Tests are NOT included as they were not requested in the specification
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- All file paths are relative to repository root
- Backend runs on localhost:8000, frontend on localhost:3000
