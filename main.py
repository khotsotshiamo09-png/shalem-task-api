from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI(title="Shalem Task Management API")

# Connect to the database
def get_connection():
    connection = sqlite3.connect("tasks.db")
    connection.row_factory = sqlite3.Row
    return connection

# Create the tasks table
with get_connection() as connection:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
             completed BOOLEAN NOT NULL DEFAULT 0
        )
    """)

class Task(BaseModel):
    title: str
    completed: bool = False

@app.get("/")
def home():
    return {"message": "Welcome to Shalem Task Management API"}

# View all tasks
@app.get("/tasks")
def get_tasks():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM tasks"
        ).fetchall()
        return [dict(row) for row in rows]

# Create a task
@app.post("/tasks")
def create_task(task: Task):
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO tasks (title, completed) VALUES (?, ?)",
            (task.title, task.completed)
        )
        task_id = cursor.lastrowid

        row = connection.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()

        return dict(row)

# Update a task
@app.put("/tasks/{task_id}")
def update_task(task_id: int, updated_task: Task):
    with get_connection() as connection:
        cursor = connection.execute(
            "UPDATE tasks SET title = ?, completed = ? WHERE id = ?",
            (updated_task.title, updated_task.completed, task_id)
        )

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")

        row = connection.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()

        return dict(row)

# Delete a task
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ?", (task_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")

        return {"message": "Task deleted successfully"}
         