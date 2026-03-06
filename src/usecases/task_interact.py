from typing import Any

from src.domain.task import Task, TaskSource
from src.repository.task_storage import TaskStorage


class TaskInteract:
    def __init__(self) -> None:
        self.storage = TaskStorage()

    def add_tasks_from_source(self, source: Any) -> int:
        if not isinstance(source, TaskSource):
            raise TypeError

        tasks = list(source.get_tasks())
        self.storage.add_tasks(tasks)
        return len(tasks)

    def get_all_tasks(self) -> list[Task]:
        return self.storage.get_list_tasks()
