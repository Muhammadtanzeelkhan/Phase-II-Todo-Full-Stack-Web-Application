# Data Model: Todo Backend API

**Feature**: Todo Backend API
**Created**: 2026-02-08
**Status**: Design Complete

## Overview

This document defines the database schema and data models for the Todo Backend API. The data model is intentionally simple, focusing on task management with strict user isolation. All models use SQLModel for ORM functionality and Pydantic validation.

## Core Entities

### Task

Represents a todo item belonging to a specific user.

**Purpose**: Store user tasks with title, description, completion status, and timestamps.

**SQLModel Definition**:
```python
class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, nullable=False)
    title: str = Field(min_length=1, max_length=200, nullable=False)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | int | Primary Key, Auto-increment | Unique identifier for the task |
| user_id | str | Not Null, Indexed, FK concept | Owner of the task (from JWT token) |
| title | str | Not Null, 1-200 chars | Task title (required) |
| description | str | Nullable, Max 1000 chars | Optional task description |
| completed | bool | Not Null, Default false, Indexed | Completion status |
| created_at | datetime | Not Null, Auto-set | Timestamp when task was created |
| updated_at | datetime | Not Null, Auto-updated | Timestamp when task was last modified |

**Indexes**:
- Primary: `id` (auto-created)
- Single: `user_id` (for user isolation queries)
- Single: `completed` (for status filtering)
- Composite: `(user_id, completed)` (for filtered user queries)

**Validation Rules**:
- `title`: Must be 1-200 characters after stripping whitespace
- `description`: If provided, max 1000 characters after stripping whitespace
- `completed`: Must be boolean (true/false)
- `user_id`: Must match authenticated user's ID from JWT token

**State Transitions**:
```
[Created] → completed=false
    ↓
[Active] ⟷ [Completed]
    ↓         ↓
[Deleted] ← [Deleted]
```

- New tasks start with `completed=false`
- Tasks can toggle between active and completed states
- Deletion is permanent (no soft delete)

### User (Reference Only)

**Note**: User entity is NOT managed by this backend. Users are managed by Better Auth on the frontend. The backend only references users by their `user_id` extracted from JWT tokens.

**Purpose**: Provide type hints and documentation for user references.

**Conceptual Structure**:
```python
# Not a database table - just for type hints
class UserReference:
    user_id: str  # Extracted from JWT "sub" claim
```

**Integration**:
- User authentication handled by Better Auth (frontend)
- Backend receives JWT token with user_id in "sub" claim
- Backend uses user_id for task ownership and isolation
- No user CRUD operations in this backend

## Request/Response Models

### TaskCreate

Used for creating new tasks (POST /api/{user_id}/tasks).

```python
class TaskCreate(SQLModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
```

**Validation**:
- `title` is required
- `title` must be 1-200 characters
- `description` is optional
- `description` max 1000 characters if provided

### TaskUpdate

Used for updating existing tasks (PUT /api/{user_id}/tasks/{id}).

```python
class TaskUpdate(SQLModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: Optional[bool] = Field(default=None)
```

**Validation**:
- All fields are optional (partial updates allowed)
- If `title` provided, must be 1-200 characters
- If `description` provided, max 1000 characters
- If `completed` provided, must be boolean

### TaskRead

Used for returning task data in responses.

```python
class TaskRead(SQLModel):
    id: int
    user_id: str
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
    updated_at: datetime
```

**Purpose**: Ensures consistent response format across all endpoints.

## Database Schema (SQL)

```sql
CREATE TABLE task (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    title VARCHAR(200) NOT NULL,
    description VARCHAR(1000),
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_task_user_id ON task(user_id);
CREATE INDEX idx_task_completed ON task(completed);
CREATE INDEX idx_task_user_completed ON task(user_id, completed);
```

## Data Relationships

```
[Better Auth Users] (external)
        |
        | user_id (string reference)
        |
        ↓
    [Tasks]
    - Owned by one user
    - Filtered by user_id in all queries
    - No foreign key constraint (user table external)
```

**Relationship Rules**:
- Each task belongs to exactly one user (user_id)
- Users can have zero or many tasks
- No cascading deletes (user deletion handled by Better Auth)
- User isolation enforced at application level (WHERE user_id = ...)

## Query Patterns

### List User Tasks
```python
# All tasks for user
tasks = await session.exec(
    select(Task).where(Task.user_id == current_user_id)
)

# Filtered by completion status
tasks = await session.exec(
    select(Task)
    .where(Task.user_id == current_user_id)
    .where(Task.completed == True)
)
```

### Get Single Task (with user isolation)
```python
task = await session.exec(
    select(Task)
    .where(Task.id == task_id)
    .where(Task.user_id == current_user_id)
).first()
```

### Create Task
```python
task = Task(
    user_id=current_user_id,
    title=task_create.title,
    description=task_create.description,
    completed=False,
    created_at=datetime.utcnow(),
    updated_at=datetime.utcnow()
)
session.add(task)
await session.commit()
await session.refresh(task)
```

### Update Task
```python
task = await session.get(Task, task_id)
if task and task.user_id == current_user_id:
    task.title = task_update.title or task.title
    task.description = task_update.description or task.description
    task.completed = task_update.completed if task_update.completed is not None else task.completed
    task.updated_at = datetime.utcnow()
    await session.commit()
    await session.refresh(task)
```

### Toggle Completion
```python
task = await session.get(Task, task_id)
if task and task.user_id == current_user_id:
    task.completed = not task.completed
    task.updated_at = datetime.utcnow()
    await session.commit()
    await session.refresh(task)
```

### Delete Task
```python
task = await session.get(Task, task_id)
if task and task.user_id == current_user_id:
    await session.delete(task)
    await session.commit()
```

## Data Constraints & Business Rules

### User Isolation (Critical)
- **Rule**: Users can ONLY access their own tasks
- **Enforcement**: Every query MUST include `WHERE user_id = current_user_id`
- **Validation**: Path `user_id` MUST match JWT token `user_id`
- **Failure**: Return 403 Forbidden if mismatch, 404 if task not found for user

### Title Validation
- **Rule**: Title is required and must be 1-200 characters
- **Enforcement**: Pydantic validation in TaskCreate/TaskUpdate
- **Failure**: Return 422 with validation error details

### Description Validation
- **Rule**: Description is optional, max 1000 characters if provided
- **Enforcement**: Pydantic validation in TaskCreate/TaskUpdate
- **Failure**: Return 422 with validation error details

### Completion Status
- **Rule**: Completed must be boolean (true/false)
- **Default**: New tasks default to completed=false
- **Toggle**: PATCH endpoint toggles current state

### Timestamps
- **Rule**: created_at set once on creation, updated_at updated on every modification
- **Enforcement**: Application logic (not database triggers)
- **Format**: UTC datetime (ISO 8601 in JSON responses)

## Performance Considerations

### Indexing Strategy
- `user_id` index: Critical for user isolation queries (most common)
- `completed` index: Supports status filtering
- Composite `(user_id, completed)` index: Optimizes filtered user queries
- Primary key `id` index: Auto-created, supports single task lookups

### Query Optimization
- Always filter by `user_id` first (uses index)
- Use `select(Task)` instead of `select(*)` when possible
- Limit result sets for large task lists (pagination in future)
- Use async operations to avoid blocking

### Connection Pooling
- Pool size: 5 connections (Neon recommendation)
- Max overflow: 10 connections
- Connection timeout: 30 seconds
- Pool pre-ping: Enabled (health checks)

## Migration Strategy

### Development
- Use `SQLModel.metadata.create_all()` for initial setup
- Drop and recreate tables as needed
- No migration tracking required

### Production
- Use Alembic for schema migrations
- Never use `create_all()` in production
- Version all schema changes
- Test migrations on staging first
- Keep rollback scripts ready

### Initial Migration (Alembic)
```python
# alembic/versions/001_create_tasks_table.py
def upgrade():
    op.create_table(
        'task',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.String(1000), nullable=True),
        sa.Column('completed', sa.Boolean(), nullable=False, default=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
    )
    op.create_index('idx_task_user_id', 'task', ['user_id'])
    op.create_index('idx_task_completed', 'task', ['completed'])
    op.create_index('idx_task_user_completed', 'task', ['user_id', 'completed'])

def downgrade():
    op.drop_index('idx_task_user_completed')
    op.drop_index('idx_task_completed')
    op.drop_index('idx_task_user_id')
    op.drop_table('task')
```

## Security Considerations

### SQL Injection Prevention
- SQLModel uses parameterized queries (safe by default)
- Never concatenate user input into SQL strings
- All user input validated by Pydantic before database operations

### Data Isolation
- User ID from JWT token (trusted source)
- Never accept user_id from request body
- Always filter by authenticated user_id
- Return 404 (not 403) for tasks not found to avoid info leakage

### Sensitive Data
- No passwords stored (handled by Better Auth)
- No PII beyond user_id reference
- Task content is user-generated (no special handling)
- Audit logging recommended for production

## Future Enhancements (Out of Scope)

- Task categories/tags
- Task due dates and reminders
- Task priority levels
- Task sharing/collaboration
- Soft deletes with archived status
- Full-text search on title/description
- Task attachments
- Task history/audit trail
- Pagination for large task lists
- Sorting options (by date, title, etc.)
