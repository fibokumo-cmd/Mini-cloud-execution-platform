from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class TaskCreate(BaseModel):
    task_type: Literal["echo"] = "echo"
    payload: dict = Field(default_factory=dict)


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    task_type: str
    payload: dict
    status: str
    result: dict | None = None
    error: str | None = None
    attempts: int
    created_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None
