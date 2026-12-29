from typing import Any, Literal
from pydantic import BaseModel, Field

class RecordedEvent(BaseModel):
    event_type: Literal["navigate", "click", "input"]
    url: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)

class CompileRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    events: list[RecordedEvent] = Field(min_length=1, max_length=500)

class WorkflowOut(BaseModel):
    id: str
    name: str
    definition: dict[str, Any]
    created_at: str

class RunRequest(BaseModel):
    headless: bool = True
