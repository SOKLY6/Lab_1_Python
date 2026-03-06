from typing import Any

from src.domain.task import Task, TaskSource
from src.repository.task_storage import TaskStorage


class TaskInteract:
    """Интерактор для работы с задачами."""
    
    def __init__(self) -> None:
        """Инициализирует хранилище."""
        self.storage = TaskStorage()

    def add_tasks_from_source(self, source: Any) -> int:
        """Добавляет задачи из источника в хранилище."""
        if not isinstance(source, TaskSource):
            raise TypeError

        tasks = list(source.get_tasks())
        self.storage.add_tasks(tasks)
        return len(tasks)

    def get_all_tasks(self) -> list[Task]:
        """Возвращает все задачи."""
        return self.storage.get_list_tasks()