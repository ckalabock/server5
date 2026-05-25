from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.dependencies import get_current_user, get_storage
from app.schemas import Task, TaskCreate, TaskStatus, TaskStatusUpdate, User
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    task_storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Task:
    return task_storage.create(payload, owner_id=current_user.id)


@router.get("", response_model=list[Task])
def list_tasks(
    current_user: Annotated[User, Depends(get_current_user)],
    task_storage: Annotated[TaskStorage, Depends(get_storage)],
    task_status: Annotated[TaskStatus | None, Query(alias="status")] = None,
    min_priority: Annotated[int | None, Query(ge=1, le=5)] = None,
) -> list[Task]:
    return task_storage.list_for_user(current_user.id, task_status, min_priority)


@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    task_storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Task:
    task = task_storage.get(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=Task)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    task_storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Task:
    task = task_storage.get(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    updated = task_storage.update_status(task_id, payload.status)
    assert updated is not None
    return updated


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    task_storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Response:
    task = task_storage.get(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if task.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot delete another user's task")
    task_storage.delete(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
