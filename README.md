# Task API

A small CRUD API for managing a to-do list, built with FastAPI. Data is stored in memory (no database) — it resets whenever the server restarts.

## Setup & Run

1. Create and activate a virtual environment (skip if you already have one):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
2. Install dependencies:
   ```
   pip install fastapi uvicorn
   ```
3. Start the server:
   ```
   python -m uvicorn main:app --reload
   ```
4. The API is now running at `http://localhost:8000`.

## Endpoints

| Method | Path        | Description                                                                      |
| ------ | ----------- | -------------------------------------------------------------------------------- |
| GET    | /           | API info                                                                         |
| GET    | /health     | Health check                                                                     |
| GET    | /tasks      | List all tasks                                                                   |
| GET    | /tasks/{id} | Get a single task by id (404 if missing)                                         |
| POST   | /tasks      | Create a new task (400 if title is missing/empty)                                |
| PUT    | /tasks/{id} | Update a task's title and/or done (400 if body is empty/invalid, 404 if missing) |
| DELETE | /tasks/{id} | Delete a task (204 on success, 404 if missing)                                   |

## Examples

List all tasks:

```
curl.exe -i http://localhost:8000/tasks
```

Get a single task by id:

```
curl.exe -i http://localhost:8000/tasks/1
```

Actual output from running the command above:

```
HTTP/1.1 200 OK
date: Mon, 03 Aug 2026 19:42:06 GMT
server: uvicorn
content-length: 40
content-type: application/json

{"id":1,"title":"Buy milk","done":false}
```

Add a new task:

```
curl.exe -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" --% -d "{\"title\":\"Wash dishes\"}"

```

Update a task (mark it done). The `--%` token below is only needed on Windows PowerShell, to stop it from mangling the quotes in the JSON body:

```
curl.exe -i -X PUT http://localhost:8000/tasks/1 -H "Content-Type: application/json" --% -d "{\"done\":true}"
curl.exe -i -X PUT http://localhost:8000/tasks/<id> -H "Content-Type: application/json" --% -d "{\"done\":true}"

-- replace <id> with task id

```

Delete a task:

```
curl.exe -i -X DELETE http://localhost:8000/tasks/1
```

## Swagger UI

Swagger UI is a web page that reads a description of your API (an OpenAPI file) and turns it into interactive documentation.

- open http://localhost:8000/docs

![Swagger UI](image.png)
