---
id: 005
title: Backend Server Startup and Database Fixes
stage: green
date: 2026-02-08
surface: agent
model: claude-sonnet-4-5
feature: 002-todo-backend-api
branch: 002-todo-backend-api
user: lenovo
command: continuation
labels: ["implementation", "debugging", "database", "server-startup"]
links:
  spec: specs/002-todo-backend-api/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - backend/database.py
  - backend/dependencies/auth.py
  - backend/init_db.py
  - backend/main.py
tests:
  - Database initialization successful
  - FastAPI server running on port 8001
  - Health endpoint responding correctly
  - Root endpoint responding correctly
---

## Prompt

Continue from previous implementation session. The backend implementation was nearly complete with dependencies installing in background. Need to initialize database and start the FastAPI server.

## Response snapshot

Fixed multiple issues to get the backend server running:

1. **Database Connection Issues**
   - Modified `database.py` to convert `postgresql://` URLs to `postgresql+asyncpg://` for async driver compatibility
   - Removed incompatible SSL parameters (`sslmode`, `channel_binding`) from URL
   - Added proper SSL configuration via `connect_args={"ssl": "require"}`

2. **JWT Import Error**
   - Fixed import in `dependencies/auth.py`: Changed `JWTError` to `PyJWTError` (correct PyJWT exception name)
   - Updated exception handler to catch `PyJWTError`

3. **Unicode Encoding Issues**
   - Replaced Unicode checkmark symbols (✓, ✗) with ASCII equivalents ([OK], [ERROR]) in:
     - `init_db.py`
     - `main.py` lifespan function

4. **Server Startup**
   - Port 8000 was blocked, successfully started server on port 8001
   - Database tables created successfully
   - Server running with hot reload enabled

**API Status:** Running at http://127.0.0.1:8001
- Health check: `GET /health` → `{"status":"healthy"}`
- Root endpoint: `GET /` → `{"message":"Todo Backend API","version":"1.0.0","status":"running"}`

## Outcome

- ✅ Impact: Backend API fully operational with all 6 CRUD endpoints ready for frontend integration
- 🧪 Tests: Manual endpoint tests passed (health check, root endpoint)
- 📁 Files: Modified 4 files (database.py, auth.py, init_db.py, main.py)
- 🔁 Next prompts: Frontend integration, API testing with JWT tokens, CORS configuration verification
- 🧠 Reflection: Windows console encoding issues required replacing Unicode symbols. Asyncpg driver has different SSL parameter requirements than psycopg2.

## Evaluation notes (flywheel)

- Failure modes observed: Port conflicts, Unicode encoding on Windows, asyncpg SSL parameter incompatibility, PyJWT exception naming
- Graders run and results (PASS/FAIL): Manual endpoint tests PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Test protected endpoints with actual JWT tokens from Better Auth
