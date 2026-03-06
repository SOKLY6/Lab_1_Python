from dataclasses import dataclass
from typing import Iterable, Protocol, runtime_checkable


@dataclass
class Task:
    id: int
    payload: str


@runtime_checkable
class TaskSource(Protocol):
    def get_tasks(self) -> Iterable[Task]: ...
