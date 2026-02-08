# Backend API Integration Guide

## Server Information

- **Base URL:** `http://127.0.0.1:8001`
- **API Prefix:** `/api`
- **Documentation:**
  - Swagger UI: http://127.0.0.1:8001/docs
  - ReDoc: http://127.0.0.1:8001/redoc

## Authentication

All task endpoints require JWT authentication via the `Authorization` header:

```
Authorization: Bearer <your_jwt_token>
```

The JWT token should contain a `sub` claim with the user ID. The backend verifies tokens using the `BETTER_AUTH_SECRET` configured in `.env`.

## API Endpoints

### Health Check
```bash
GET /health
# Response: {"status": "healthy"}
```

### List Tasks
```bash
GET /api/{user_id}/tasks?status=all
# Query params: status (optional) = all | pending | completed
# Headers: Authorization: Bearer <token>
```

**Example Response:**
```json
[
  {
    "id": 1,
    "user_id": "user123",
    "title": "Complete project",
    "description": "Finish the todo app",
    "completed": false,
    "created_at": "2026-02-08T10:00:00",
    "updated_at": "2026-02-08T10:00:00"
  }
]
```

### Create Task
```bash
POST /api/{user_id}/tasks
# Headers: Authorization: Bearer <token>, Content-Type: application/json
# Body: {"title": "Task title", "description": "Optional description"}
```

**Example Request:**
```json
{
  "title": "Buy groceries",
  "description": "Milk, eggs, bread"
}
```

### Get Single Task
```bash
GET /api/{user_id}/tasks/{task_id}
# Headers: Authorization: Bearer <token>
```

### Update Task
```bash
PUT /api/{user_id}/tasks/{task_id}
# Headers: Authorization: Bearer <token>, Content-Type: application/json
# Body: {"title": "Updated title", "description": "Updated desc", "completed": true}
```

**Note:** All fields in the body are optional. Only provided fields will be updated.

### Toggle Task Completion
```bash
PATCH /api/{user_id}/tasks/{task_id}/complete
# Headers: Authorization: Bearer <token>
```

This endpoint toggles the `completed` status (true ↔ false).

### Delete Task
```bash
DELETE /api/{user_id}/tasks/{task_id}
# Headers: Authorization: Bearer <token>
# Response: 204 No Content
```

## Error Responses

### 401 Unauthorized
```json
{"detail": "Not authenticated"}
```
Causes:
- Missing Authorization header
- Invalid JWT token
- Expired JWT token
- Token missing "sub" claim

### 403 Forbidden
```json
{"detail": "Forbidden"}
```
Causes:
- User ID in path doesn't match user ID in JWT token

### 404 Not Found
```json
{"detail": "Task not found"}
```
Causes:
- Task doesn't exist
- Task belongs to a different user

### 422 Unprocessable Entity
```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```
Causes:
- Validation errors (missing required fields, invalid data types, etc.)

## Frontend Integration (Next.js)

### 1. Update CORS Settings

If your frontend runs on a different port than `http://localhost:3000`, update `backend/.env`:

```env
BETTER_AUTH_URL=http://localhost:3002
```

Then restart the backend server.

### 2. Create API Client

```typescript
// lib/api.ts
const API_BASE_URL = 'http://127.0.0.1:8001/api';

export async function getTasks(userId: string, token: string, status?: 'all' | 'pending' | 'completed') {
  const url = new URL(`${API_BASE_URL}/${userId}/tasks`);
  if (status) url.searchParams.set('status', status);

  const response = await fetch(url.toString(), {
    headers: {
      'Authorization': `Bearer ${token}`,
    },
  });

  if (!response.ok) throw new Error('Failed to fetch tasks');
  return response.json();
}

export async function createTask(userId: string, token: string, data: { title: string; description?: string }) {
  const response = await fetch(`${API_BASE_URL}/${userId}/tasks`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  });

  if (!response.ok) throw new Error('Failed to create task');
  return response.json();
}

export async function toggleTaskCompletion(userId: string, token: string, taskId: number) {
  const response = await fetch(`${API_BASE_URL}/${userId}/tasks/${taskId}/complete`, {
    method: 'PATCH',
    headers: {
      'Authorization': `Bearer ${token}`,
    },
  });

  if (!response.ok) throw new Error('Failed to toggle task');
  return response.json();
}

export async function deleteTask(userId: string, token: string, taskId: number) {
  const response = await fetch(`${API_BASE_URL}/${userId}/tasks/${taskId}`, {
    method: 'DELETE',
    headers: {
      'Authorization': `Bearer ${token}`,
    },
  });

  if (!response.ok) throw new Error('Failed to delete task');
}
```

### 3. Usage in Components

```typescript
'use client';

import { useEffect, useState } from 'react';
import { getTasks, createTask, toggleTaskCompletion, deleteTask } from '@/lib/api';

export default function TaskList({ userId, token }: { userId: string; token: string }) {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadTasks();
  }, []);

  async function loadTasks() {
    try {
      const data = await getTasks(userId, token);
      setTasks(data);
    } catch (error) {
      console.error('Error loading tasks:', error);
    } finally {
      setLoading(false);
    }
  }

  async function handleCreate(title: string) {
    try {
      await createTask(userId, token, { title });
      await loadTasks(); // Refresh list
    } catch (error) {
      console.error('Error creating task:', error);
    }
  }

  async function handleToggle(taskId: number) {
    try {
      await toggleTaskCompletion(userId, token, taskId);
      await loadTasks(); // Refresh list
    } catch (error) {
      console.error('Error toggling task:', error);
    }
  }

  async function handleDelete(taskId: number) {
    try {
      await deleteTask(userId, token, taskId);
      await loadTasks(); // Refresh list
    } catch (error) {
      console.error('Error deleting task:', error);
    }
  }

  if (loading) return <div>Loading...</div>;

  return (
    <div>
      {tasks.map((task) => (
        <div key={task.id}>
          <input
            type="checkbox"
            checked={task.completed}
            onChange={() => handleToggle(task.id)}
          />
          <span>{task.title}</span>
          <button onClick={() => handleDelete(task.id)}>Delete</button>
        </div>
      ))}
    </div>
  );
}
```

## Testing with curl

### Get a JWT token from Better Auth first, then:

```bash
# Set your token and user ID
TOKEN="your_jwt_token_here"
USER_ID="your_user_id_here"

# List all tasks
curl -H "Authorization: Bearer $TOKEN" \
  http://127.0.0.1:8001/api/$USER_ID/tasks

# Create a task
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Test task","description":"Testing the API"}' \
  http://127.0.0.1:8001/api/$USER_ID/tasks

# Toggle completion (replace 1 with actual task ID)
curl -X PATCH \
  -H "Authorization: Bearer $TOKEN" \
  http://127.0.0.1:8001/api/$USER_ID/tasks/1/complete

# Delete a task (replace 1 with actual task ID)
curl -X DELETE \
  -H "Authorization: Bearer $TOKEN" \
  http://127.0.0.1:8001/api/$USER_ID/tasks/1
```

## Troubleshooting

### CORS Errors
- Ensure `BETTER_AUTH_URL` in `.env` matches your frontend URL
- Restart the backend server after changing `.env`

### 401 Unauthorized
- Verify JWT token is valid and not expired
- Check that `BETTER_AUTH_SECRET` matches between frontend and backend
- Ensure token contains "sub" claim with user ID

### 403 Forbidden
- User ID in URL path must match user ID in JWT token's "sub" claim

### Connection Refused
- Verify backend server is running: `curl http://127.0.0.1:8001/health`
- Check that you're using the correct port (8001)
