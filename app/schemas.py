
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# USERS

class UserCreate(BaseModel):
    email: str = Field(max_length=255)
    display_name: str = Field(min_length=1, max_length=255)
    role: Literal["operator", "admin"] = "operator"


class UserUpdate(BaseModel):
    email: str | None = Field(default=None, max_length=255)
    display_name: str | None = Field(default=None, min_length=1, max_length=255)
    role: Literal["operator", "admin"] | None = None

    @field_validator("email", "display_name", "role", mode="before")
    @classmethod
    def validate_required_fields(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value


class UserRead(ORMModel):
    id: int
    email: str
    display_name: str
    role: str
    created_at: datetime


# PROJECTS

class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None

    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, value):
        if value is None:
            raise ValueError("Name cannot be null")
        return value


class ProjectRead(ORMModel):
    id: int
    name: str
    description: str | None
    created_at: datetime


# LABELS

class LabelCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    color: str = Field(default="#6b7280", pattern=r"^#[0-9A-Fa-f]{6}$")


class LabelUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=64)
    color: str | None = Field(
        default=None,
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    @field_validator("name", "color", mode="before")
    @classmethod
    def validate_required_fields(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value


class LabelRead(ORMModel):
    id: int
    name: str
    color: str


# TASKS

class TaskCreate(BaseModel):
    project_id: int
    assignee_id: int | None = None
    label_id: int | None = None
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    status: Literal["open", "in_progress", "done"] = "open"
    priority: Literal["low", "medium", "high"] = "medium"


class TaskUpdate(BaseModel):
    project_id: int | None = None
    assignee_id: int | None = None
    label_id: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: Literal["open", "in_progress", "done"] | None = None
    priority: Literal["low", "medium", "high"] | None = None

    @field_validator(
        "project_id", "title", "status", "priority",
        mode="before"
    )
    @classmethod
    def validate_required_fields(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value


class TaskRead(ORMModel):
    id: int
    project_id: int
    assignee_id: int | None
    label_id: int | None
    title: str
    description: str | None
    status: str
    priority: str
    created_at: datetime
    updated_at: datetime


# COMMENTS

class CommentCreate(BaseModel):
    task_id: int
    author_id: int
    body: str = Field(min_length=1)

    @field_validator("body")
    @classmethod
    def validate_body(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Comment body cannot be empty")
        return value


class CommentUpdate(BaseModel):
    task_id: int | None = None
    author_id: int | None = None
    body: str | None = Field(default=None, min_length=1)

    @field_validator("task_id", "author_id", "body", mode="before")
    @classmethod
    def validate_required_fields(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value

    @field_validator("body")
    @classmethod
    def validate_body(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Comment body cannot be empty")
        return value


class CommentRead(ORMModel):
    id: int
    task_id: int
    author_id: int
    body: str
    created_at: datetime
