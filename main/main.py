import asyncio
import sqlite3

from fastapi import FastAPI, HTTPException, status

from app.database import create_table, get_connection
from app.logger import logger
from app.models import TaskCreate, TaskUpdate

app = FastAPI(title="Task Manager API")

create_table()


@app.get("/")
def home():
    """Return API welcome message."""
    return {"message": "Task Manager API is running"}


@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate):
    """Create a new task."""
    connection = get_connection()

    try:
        existing_task = connection.execute(
            "SELECT id FROM tasks WHERE title = ?", (task.title,)
        ).fetchone()

        if existing_task:
            raise HTTPException(
                status_code=409, detail="Task with this title already exists"
            )

        cursor = connection.execute(
            """
            INSERT INTO tasks (title, description, status, priority, due_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                task.title,
                task.description,
                task.status,
                task.priority,
                task.due_date.isoformat() if task.due_date else None,
            ),
        )

        connection.commit()
        task_id = cursor.lastrowid

    except sqlite3.Error:
        connection.rollback()
        logger.exception("Database error while creating task")
        raise HTTPException(
            status_code=500, detail="Database error while creating task"
        )

    finally:
        connection.close()

    logger.info("Task created: %s", task_id)

    return {"id": task_id, "message": "Task created successfully"}


@app.get("/tasks")
def get_tasks(status: str | None = None, priority: int | None = None):
    """Get all tasks with optional filters."""
    connection = get_connection()

    query = "SELECT * FROM tasks WHERE 1=1"
    values = []

    if status:
        query += " AND status = ?"
        values.append(status)

    if priority is not None:
        query += " AND priority = ?"
        values.append(priority)

    tasks = connection.execute(query, values).fetchall()
    connection.close()

    return [dict(task) for task in tasks]


@app.get("/tasks/stats")
def get_task_stats():
    """Return task statistics."""
    connection = get_connection()

    total = connection.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]

    todo = connection.execute(
        "SELECT COUNT(*) FROM tasks WHERE status = ?", ("todo",)
    ).fetchone()[0]

    doing = connection.execute(
        "SELECT COUNT(*) FROM tasks WHERE status = ?", ("doing",)
    ).fetchone()[0]

    done = connection.execute(
        "SELECT COUNT(*) FROM tasks WHERE status = ?", ("done",)
    ).fetchone()[0]

    connection.close()

    return {"total_tasks": total, "todo": todo, "doing": doing, "done": done}


@app.get("/tasks/async")
async def async_tasks():
    """Return an asynchronous response."""
    await asyncio.sleep(1)
    return {"message": "Async route working"}


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    """Get one task by ID."""
    connection = get_connection()

    task = connection.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()

    connection.close()

    if task is None:
        logger.warning("Task not found: %s", task_id)
        raise HTTPException(status_code=404, detail="Task not found")

    return dict(task)


@app.patch("/tasks/{task_id}")
def update_task(task_id: int, task: TaskUpdate):
    """Update an existing task."""
    connection = get_connection()

    existing_task = connection.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()

    if existing_task is None:
        connection.close()
        logger.warning("Task not found for update: %s", task_id)
        raise HTTPException(status_code=404, detail="Task not found")

    updates = task.model_dump(exclude_unset=True)

    if not updates:
        connection.close()
        raise HTTPException(status_code=422, detail="No fields to update")

    if any(value is None for key, value in updates.items() if key != "due_date"):
        connection.close()
        raise HTTPException(status_code=422, detail="Fields cannot be null")

    if "due_date" in updates and updates["due_date"] is not None:
        updates["due_date"] = updates["due_date"].isoformat()

    set_clause = ", ".join(f"{key} = ?" for key in updates)

    values = list(updates.values())
    values.append(task_id)

    connection.execute(f"UPDATE tasks SET {set_clause} WHERE id = ?", values)

    connection.commit()
    connection.close()

    logger.info("Task updated: %s", task_id)

    return {"message": "Task updated successfully"}


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    """Delete an existing task."""
    connection = get_connection()

    task = connection.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()

    if task is None:
        connection.close()
        logger.warning("Task not found for deletion: %s", task_id)
        raise HTTPException(status_code=404, detail="Task not found")

    connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

    connection.commit()
    connection.close()

    logger.info("Task deleted: %s", task_id)

    return {"message": "Task deleted successfully"}
