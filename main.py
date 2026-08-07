# IMPORTS
from fastapi import FastAPI  # the web framework itself - creates the app and route decorators (@app.get, @app.post, ...)
from fastapi.responses import JSONResponse  # lets us return a custom status code (400/404) alongside a JSON body
from pydantic import BaseModel  # base class for defining the shape of incoming request bodies (TaskCreate, TaskUpdate)

import sqlite3  # built-in Python library for talking to SQLite databases --- W3 A2

# Create FastAPI app instance
app = FastAPI()

# In-memory "database" - a plain list of task dicts.
# Resets every time the server restarts (no real database yet).
tasks = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Do laundry", "done": False},
    {"id": 3, "title": "Clean room", "done": True},
]


# ---------- Stage 1: root and health ----------
# Front-door endpoint describing the API, plus a health check
# that tools/load balancers can ping to confirm the server is alive.

@app.get("/")
def read_root():
    """Describes the API: name, version, and available endpoints."""
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"]
    }

@app.get("/health")
def health_check():
    """Confirms the server is up and responding."""
    return {"status": "ok"}


# ---------- Stage 2: read tasks ----------
# Read-only endpoints: list every task, or fetch one by id.
# Fetching a missing id returns 404 instead of an empty 200.

@app.get("/tasks")
def get_tasks():
    """Returns every task in the list."""
    return tasks

@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    """Returns a single task by id, or 404 if it doesn't exist."""
    for task in tasks:
        if task["id"] == task_id:
            return task
    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"},
    )


# ---------- Stage 3: create task ----------
# TaskCreate describes the JSON body POST /tasks expects.
# title is optional here (rather than required) so a missing title
# reaches our own validation below instead of being auto-rejected
# by FastAPI with its own 422 error format.

class TaskCreate(BaseModel):
    title: str | None = None

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    """Creates a new task from a title. Returns 400 if the title is missing or empty."""
    # Reject missing/blank titles with our own 400 + JSON error.
    if not task.title or not task.title.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "title is required"},
        )

    # New tasks always start as not done; id is one past the highest
    # existing id (safer than len(tasks)+1 once deletes are possible).
    next_id = max((t["id"] for t in tasks), default=0) + 1
    new_task = {
        "id": next_id,
        "title": task.title,
        "done": False
    }
    tasks.append(new_task)
    return new_task


# ---------- Stage 4: update and delete ----------
# TaskUpdate fields are both optional, since PUT here allows updating
# just the title, just done, or both - whatever the client sends.

class TaskUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None

@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskUpdate):
    """Updates a task's title and/or done status. Returns 400 for an empty/invalid body, 404 for an unknown id."""
    for t in tasks:
        if t["id"] == task_id:
            # Body must actually change something.
            if task.title is None and task.done is None:
                return JSONResponse(
                    status_code=400,
                    content={"error": "title or done is required"},
                )
            # If a title was sent, it can't be blank.
            if task.title is not None and not task.title.strip():
                return JSONResponse(
                    status_code=400,
                    content={"error": "title cannot be empty"},
                )
            # Only overwrite the fields that were actually provided.
            if task.title is not None:
                t["title"] = task.title
            if task.done is not None:
                t["done"] = task.done
            return t
    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"},
    )

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    """Deletes a task by id. Returns 404 if it doesn't exist."""
    for t in tasks:
        if t["id"] == task_id:
            tasks.remove(t)
            # 204 No Content means no response body on success.
            return
    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"},
    )

# ----------------------------------------------------------- #
# W3 A2 Connecting your CRUD to the database#


# ---------- Stage 0: create SQLite database ----------

conn = sqlite3.connect("tasks.db") # Make a connection to the SQLite database file (or create it if it doesn't exist)

cursor = conn.cursor() # Create a cursor object to execute SQL commands

cursor.execute("""CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, title TEXT, done BOOLEAN)""") # Create the tasks table if it doesn't exist
conn.commit() # Save the changes to the database

cursor.execute("SELECT COUNT(*) FROM tasks")    # Check how many tasks are currently in the table
count = cursor.fetchone()[0]                    # Fetch the count of tasks from the query result

# If there are no tasks in the table, insert some default tasks
if count == 0:
    cursor.executemany(
        "INSERT INTO tasks (title, done) VALUES (?, ?)",
        [
            ("Buy milk", False),
            ("Do laundry", False),
            ("Clean room", True),
        ]
    )
    conn.commit() # Save the inserted default tasks to the database



    