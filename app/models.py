from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    status: Literal["todo", "doing", "done"] = "todo"
    priority: int = Field(default=1, ge=1, le=3)
    due_date: date | None = None


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    status: Literal["todo", "doing", "done"] | None = None
    priority: int | None = Field(default=None, ge=1, le=3)
    due_date: date | None = None
