from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_storage, require_admin
from app.schemas import User
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
def get_stats(
    _admin: Annotated[User, Depends(require_admin)],
    task_storage: Annotated[TaskStorage, Depends(get_storage)],
) -> dict:
    return task_storage.stats()


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_any_task(
    task_id: int,
    _admin: Annotated[User, Depends(require_admin)],
    task_storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Response:
    if not task_storage.delete(task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
