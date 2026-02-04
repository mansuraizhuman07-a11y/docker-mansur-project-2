from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app import models, schemas
from app.database import get_db, engine

app = FastAPI(title="Task Manager")

@app.on_event("startup")
async def startup() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)

@app.post(
    "/tasks",
    response_model=schemas.TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_task(
    task: schemas.TaskCreate,
    db: AsyncSession = Depends(get_db),
):
    new_task = models.Task(
        title=task.title,
        description=task.description,
    )
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)
    return new_task

@app.get("/tasks", response_model=list[schemas.TaskResponse])
async def get_tasks(
    completed: Optional[bool] = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(models.Task)
    if completed is not None:
        query = query.where(models.Task.completed == completed)

    result = await db.execute(query)
    return result.scalars().all()

@app.get("/tasks/{task_id}", response_model=schemas.TaskResponse)
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(models.Task).where(models.Task.id == task_id)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return task