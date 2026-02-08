from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from typing import List, Optional
from datetime import datetime

from database import get_db
from dependencies.auth import get_current_user, validate_user_access
from models.task import Task, TaskCreate, TaskUpdate, TaskRead

router = APIRouter()


@router.get("/{user_id}/tasks", response_model=List[TaskRead])
async def list_tasks(
    user_id: str,
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List all tasks for the authenticated user.

    Args:
        user_id: User ID from path (must match JWT token user_id)
        status_filter: Optional filter (all/pending/completed)
        current_user: User ID from JWT token
        db: Database session

    Returns:
        List[TaskRead]: List of tasks belonging to the user

    Raises:
        HTTPException: 401 if not authenticated, 403 if user_id mismatch
    """
    # Validate user access
    validate_user_access(user_id, current_user)

    # Build query with user isolation
    query = select(Task).where(Task.user_id == current_user)

    # Apply status filter if provided
    if status_filter == "completed":
        query = query.where(Task.completed == True)
    elif status_filter == "pending":
        query = query.where(Task.completed == False)
    # "all" or None = no additional filter

    # Execute query
    result = await db.execute(query)
    tasks = result.scalars().all()

    return tasks


@router.post("/{user_id}/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    user_id: str,
    task_data: TaskCreate,
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new task for the authenticated user.

    Args:
        user_id: User ID from path (must match JWT token user_id)
        task_data: Task creation data
        current_user: User ID from JWT token
        db: Database session

    Returns:
        TaskRead: Created task with id and timestamps

    Raises:
        HTTPException: 401 if not authenticated, 403 if user_id mismatch, 422 if validation fails
    """
    # Validate user access
    validate_user_access(user_id, current_user)

    # Create task with authenticated user_id
    task = Task(
        user_id=current_user,
        title=task_data.title,
        description=task_data.description,
        completed=False,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    # Save to database
    db.add(task)
    await db.commit()
    await db.refresh(task)

    return task


@router.patch("/{user_id}/tasks/{id}/complete", response_model=TaskRead)
async def toggle_task_completion(
    user_id: str,
    id: int,
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Toggle task completion status.

    Args:
        user_id: User ID from path (must match JWT token user_id)
        id: Task ID
        current_user: User ID from JWT token
        db: Database session

    Returns:
        TaskRead: Updated task with toggled completion status

    Raises:
        HTTPException: 401 if not authenticated, 403 if user_id mismatch, 404 if task not found
    """
    # Validate user access
    validate_user_access(user_id, current_user)

    # Query task with user isolation
    result = await db.execute(
        select(Task).where(Task.id == id, Task.user_id == current_user)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    # Toggle completion status
    task.completed = not task.completed
    task.updated_at = datetime.utcnow()

    await db.commit()
    await db.refresh(task)

    return task


@router.put("/{user_id}/tasks/{id}", response_model=TaskRead)
async def update_task(
    user_id: str,
    id: int,
    task_data: TaskUpdate,
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update an existing task.

    Args:
        user_id: User ID from path (must match JWT token user_id)
        id: Task ID
        task_data: Task update data
        current_user: User ID from JWT token
        db: Database session

    Returns:
        TaskRead: Updated task

    Raises:
        HTTPException: 401 if not authenticated, 403 if user_id mismatch, 404 if task not found, 422 if validation fails
    """
    # Validate user access
    validate_user_access(user_id, current_user)

    # Query task with user isolation
    result = await db.execute(
        select(Task).where(Task.id == id, Task.user_id == current_user)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    # Update fields if provided
    if task_data.title is not None:
        task.title = task_data.title
    if task_data.description is not None:
        task.description = task_data.description
    if task_data.completed is not None:
        task.completed = task_data.completed

    task.updated_at = datetime.utcnow()

    await db.commit()
    await db.refresh(task)

    return task


@router.delete("/{user_id}/tasks/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    user_id: str,
    id: int,
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete a task.

    Args:
        user_id: User ID from path (must match JWT token user_id)
        id: Task ID
        current_user: User ID from JWT token
        db: Database session

    Returns:
        None (204 No Content)

    Raises:
        HTTPException: 401 if not authenticated, 403 if user_id mismatch, 404 if task not found
    """
    # Validate user access
    validate_user_access(user_id, current_user)

    # Query task with user isolation
    result = await db.execute(
        select(Task).where(Task.id == id, Task.user_id == current_user)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    # Delete task
    await db.delete(task)
    await db.commit()

    return None


@router.get("/{user_id}/tasks/{id}", response_model=TaskRead)
async def get_task(
    user_id: str,
    id: int,
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get a single task by ID.

    Args:
        user_id: User ID from path (must match JWT token user_id)
        id: Task ID
        current_user: User ID from JWT token
        db: Database session

    Returns:
        TaskRead: Task details

    Raises:
        HTTPException: 401 if not authenticated, 403 if user_id mismatch, 404 if task not found
    """
    # Validate user access
    validate_user_access(user_id, current_user)

    # Query task with user isolation
    result = await db.execute(
        select(Task).where(Task.id == id, Task.user_id == current_user)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return task
