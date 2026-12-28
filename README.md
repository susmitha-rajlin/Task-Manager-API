# Task Manager API

A simple Task Manager backend application built using Python and FastAPI.

## Features

- Create new tasks
- View all tasks
- Filter tasks by status and priority
- View a single task by ID
- Update existing tasks
- Delete tasks
- View task statistics
- Asynchronous API route
- Duplicate task prevention
- Input validation and error handling
- SQLite database storage
- Application logging

## Technologies Used

- Python
- FastAPI
- SQLite
- Pydantic
- Pytest
- HTTPX
- Ruff
- Python-dotenv

## Task Fields

- ID
- Title
- Description
- Status
- Priority
- Due Date

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /tasks | Create a task |
| GET | /tasks | Get all tasks |
| GET | /tasks/stats | Get task statistics |
| GET | /tasks/{task_id} | Get a task by ID |
| PATCH | /tasks/{task_id} | Update a task |
| DELETE | /tasks/{task_id} | Delete a task |
| GET | /tasks/async | Test async route |

## Error Handling

- 404 - Task not found
- 409 - Duplicate task
- 422 - Validation error

## Installation

Install dependencies:

    pip install -r requirements.txt

## Run the Application

    python -m uvicorn app.main:app --reload

Open Swagger documentation:

    http://127.0.0.1:8000/docs

## Run Tests

    python -m pytest -v

## Code Quality

    python -m ruff check app
    python -m ruff format app

## Database

SQLite is used to store task information persistently.

## Project Status

Core API development and testing completed.
## Project Features

- Create, view, update, and delete tasks.
- Filter tasks by status and priority.
- Validate task inputs using Pydantic.
- Store task data in SQLite.
- Handle HTTP errors.
- Log application events.
- Support asynchronous API operations.
- Test endpoints using Pytest.
- Format and check code using Ruff.
