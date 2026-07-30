from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()

# Sample list of tasks
tasks = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Do laundry", "done": False},
    {"id": 3, "title": "Clean room", "done": True},
]

# Define a Pydantic model for creating a new task
class TaskCreate(BaseModel):
    title: str | None = None

# Create a new task with the given title
@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    if not task.title or not task.title.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "title is required"},
        )

    next_id = max((t["id"] for t in tasks), default=0) + 1
    new_task = {
        "id": next_id,
        "title": task.title,
        "done": False
    }
    tasks.append(new_task)
    return new_task


# Define API endpoints - default route, health check, get all tasks, and get a specific task by ID
@app.get("/")
def read_root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"]
    }

# Retrieves the health status of the API
@app.get("/health")
def health_check():
    return {"status": "ok"}

# Retrieves all tasks
@app.get("/tasks")
def get_tasks():
    return tasks

# Retrieves a specific task by its ID
@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"},
    )

