# Data Model: Todo Frontend Application

## Core Entities

### User
Represents the authenticated user in the frontend application

**Fields**:
- `id`: string - Unique identifier for the user
- `email`: string - User's email address
- `name`: string - User's display name
- `avatar`: string? - Optional avatar URL or initials

**State transitions**:
- Unauthenticated → Authenticated (on successful login)
- Authenticated → Unauthenticated (on logout/expired session)

### Task
Represents a task item in the frontend application

**Fields**:
- `id`: number | string - Unique identifier for the task
- `userId`: string - Reference to the user who owns the task
- `title`: string - Required title (1-200 characters)
- `description`: string? - Optional description (nullable)
- `completed`: boolean - Whether the task is completed (default: false)
- `createdAt`: Date - Timestamp when task was created
- `updatedAt`: Date - Timestamp when task was last updated

**State transitions**:
- Pending → Completed (when user marks as complete)
- Completed → Pending (when user unmarks as complete)

### Session
Represents the current authentication state

**Fields**:
- `user`: User? - Current user data if authenticated
- `isLoading`: boolean - Whether session state is being loaded
- `error`: string? - Error message if session loading failed

## Frontend-Specific Models

### TaskFilter
Represents the current filter state for task display

**Values**:
- `all` - Show all tasks
- `active` - Show only incomplete tasks
- `completed` - Show only completed tasks

### APIResponse<T>
Standardized response format from API calls

**Structure**:
- `data`: T? - The response data if successful
- `error`: string? - Error message if request failed
- `success`: boolean - Whether the request was successful

### FormState
Represents the state of form interactions

**Fields**:
- `isLoading`: boolean - Whether the form submission is in progress
- `error`: string? - Error message if submission failed
- `success`: boolean - Whether the submission was successful
- `message`: string? - Success or info message

## Validation Rules

### Task Validation
- `title` must be 1-200 characters
- `description` can be up to ~1000 characters if provided
- `completed` must be a boolean value
- `userId` must match the authenticated user's ID

### User Validation
- `email` must be a valid email format
- `name` should be 1-100 characters

## UI State Models

### TaskListState
State for the task list view

**Fields**:
- `tasks`: Task[] - Current list of tasks
- `filter`: TaskFilter - Current active filter
- `isLoading`: boolean - Whether tasks are being loaded
- `error`: string? - Error message if loading failed
- `isEmpty`: boolean - Whether the list is empty for the current filter

### ThemeState
Represents the current theme preference

**Values**:
- `light` - Light mode
- `dark` - Dark mode
- `system` - Follow system preference